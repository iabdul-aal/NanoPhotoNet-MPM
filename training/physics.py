# Copyright (c) 2026 Islam I. Abdulaal (Alexandria University, es-eslam.ibrahim2026@alexu.edu.eg)
# and Omar A. M. Abdelraouf (IMRE, A*STAR, omar_abdelrahman@a-star.edu.sg). All rights reserved.
#
# Licensed under the MIT License (the "License"); you may not use this file except in compliance
# with the License. You may obtain a copy of the License at
#
#     https://opensource.org/licenses/MIT
#
# Unless required by applicable law or agreed to in writing, software distributed under the License
# is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express
# or implied. See the License for the specific language governing permissions and limitations under
# the License.

from __future__ import annotations



import torch



PI2 = 2.0 * 3.141592653589793



def alpha_db_cm_to_np_per_m(alpha_db_cm: torch.Tensor) -> torch.Tensor:

    return alpha_db_cm * (100.0 * torch.log(torch.tensor(10.0, device=alpha_db_cm.device, dtype=alpha_db_cm.dtype)) / 10.0)



def compute_coupling_Gamma(E_pump: torch.Tensor, E_signal: torch.Tensor, dx: float=1.0, dy: float=1.0) -> torch.Tensor:

    del dx, dy

    dim_sum = tuple(range(1, E_pump.dim()))

    numerator = torch.sum(E_pump * torch.conj(E_signal), dim=dim_sum)

    power_pump = torch.sum(torch.abs(E_pump) ** 2, dim=dim_sum)

    power_signal = torch.sum(torch.abs(E_signal) ** 2, dim=dim_sum)

    denom = torch.clamp(power_pump * power_signal, min=1e-24)

    overlap_factor = torch.abs(numerator) ** 2 / denom

    return torch.sqrt(torch.clamp(overlap_factor, min=0.0, max=1.0))



class PhysicsConversionBlock:



    def __init__(self, wl_p: float=7.75e-07, wl_s: float=1.55e-06, dx: float=4.7e-08, dy: float=3.1e-08):

        self.wl_p = wl_p

        self.wl_s = wl_s

        self.dx = dx

        self.dy = dy



    def __call__(self, fields_pump: torch.Tensor, fields_signal: torch.Tensor, n_ef_pump: torch.Tensor, n_ef_signal: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:

        Gamma = compute_coupling_Gamma(fields_pump, fields_signal, self.dx, self.dy)

        beta_p = PI2 / self.wl_p * n_ef_pump

        beta_s = PI2 / self.wl_s * n_ef_signal

        delta_beta = beta_p - 2.0 * beta_s

        if Gamma.dim() == 1:

            Gamma = Gamma.unsqueeze(-1)

        return (Gamma, delta_beta)



def compute_cwe_residuals(z: torch.Tensor, pred_envelopes: torch.Tensor, K: torch.Tensor, delta_beta: torch.Tensor, alpha: torch.Tensor, length_scale: float=0.005) -> dict[str, torch.Tensor]:

    A_p_real = pred_envelopes[:, 0:1]

    A_p_imag = pred_envelopes[:, 1:2]

    A_s_real = pred_envelopes[:, 2:3]

    A_s_imag = pred_envelopes[:, 3:4]

    A_i_real = pred_envelopes[:, 4:5]

    A_i_imag = pred_envelopes[:, 5:6]

    ones = torch.ones_like(A_p_real)

    dAp_r_dz = torch.autograd.grad(A_p_real, z, grad_outputs=ones, create_graph=True)[0]

    dAp_i_dz = torch.autograd.grad(A_p_imag, z, grad_outputs=ones, create_graph=True)[0]

    dAs_r_dz = torch.autograd.grad(A_s_real, z, grad_outputs=ones, create_graph=True)[0]

    dAs_i_dz = torch.autograd.grad(A_s_imag, z, grad_outputs=ones, create_graph=True)[0]

    dAi_r_dz = torch.autograd.grad(A_i_real, z, grad_outputs=ones, create_graph=True)[0]

    dAi_i_dz = torch.autograd.grad(A_i_imag, z, grad_outputs=ones, create_graph=True)[0]

    dAp_dz = torch.complex(dAp_r_dz, dAp_i_dz)

    dAs_dz = torch.complex(dAs_r_dz, dAs_i_dz)

    dAi_dz = torch.complex(dAi_r_dz, dAi_i_dz)

    Ap = torch.complex(A_p_real, A_p_imag)

    As = torch.complex(A_s_real, A_s_imag)

    Ai = torch.complex(A_i_real, A_i_imag)

    phase = torch.exp(1j * delta_beta * z)

    phase_conj = torch.conj(phase)

    res_p = dAp_dz + alpha[:, 0:1] / 2.0 * Ap - 1j * K * As * Ai * phase

    res_s = dAs_dz + alpha[:, 1:2] / 2.0 * As - 1j * K * Ap * torch.conj(Ai) * phase_conj

    res_i = dAi_dz + alpha[:, 2:3] / 2.0 * Ai - 1j * K * Ap * torch.conj(As) * phase_conj

    scale = torch.as_tensor(length_scale, dtype=pred_envelopes.dtype, device=pred_envelopes.device)

    return {'p': torch.mean(torch.abs(res_p * scale) ** 2), 's': torch.mean(torch.abs(res_s * scale) ** 2), 'i': torch.mean(torch.abs(res_i * scale) ** 2)}



def solve_cwe_rk4(z_eval: torch.Tensor, K: torch.Tensor, delta_beta: torch.Tensor, alpha: torch.Tensor, ic_vals: torch.Tensor, steps: int=128) -> torch.Tensor:



    def rhs(t, Ap, As, Ai):

        phase = torch.exp(1j * delta_beta * t)

        phase_conj = torch.conj(phase)

        dAp = -alpha[:, 0:1] / 2.0 * Ap + 1j * K * As * Ai * phase

        dAs = -alpha[:, 1:2] / 2.0 * As + 1j * K * Ap * torch.conj(Ai) * phase_conj

        dAi = -alpha[:, 2:3] / 2.0 * Ai + 1j * K * Ap * torch.conj(As) * phase_conj

        return (dAp, dAs, dAi)

    dtype = torch.complex64 if z_eval.dtype == torch.float32 else torch.complex128

    Ap = torch.complex(ic_vals[:, 0:1], torch.zeros_like(ic_vals[:, 0:1])).to(dtype)

    As = torch.complex(ic_vals[:, 1:2], torch.zeros_like(ic_vals[:, 1:2])).to(dtype)

    Ai = torch.complex(ic_vals[:, 2:3], torch.zeros_like(ic_vals[:, 2:3])).to(dtype)

    dt = z_eval / float(steps)

    t = torch.zeros_like(z_eval)

    for _ in range(steps):

        k1 = rhs(t, Ap, As, Ai)

        k2 = rhs(t + 0.5 * dt, Ap + 0.5 * dt * k1[0], As + 0.5 * dt * k1[1], Ai + 0.5 * dt * k1[2])

        k3 = rhs(t + 0.5 * dt, Ap + 0.5 * dt * k2[0], As + 0.5 * dt * k2[1], Ai + 0.5 * dt * k2[2])

        k4 = rhs(t + dt, Ap + dt * k3[0], As + dt * k3[1], Ai + dt * k3[2])

        Ap = Ap + dt / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])

        As = As + dt / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        Ai = Ai + dt / 6.0 * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        t = t + dt

    return torch.cat([Ap.real, Ap.imag, As.real, As.imag, Ai.real, Ai.imag], dim=-1).to(z_eval.dtype)



def compute_bc_residuals(pred_fields: torch.Tensor, grid_size: int) -> torch.Tensor:

    B, C, N = pred_fields.shape

    fields_2d = pred_fields.view(B, C, grid_size, grid_size)

    bc_top = fields_2d[:, :, 0, :]

    bc_bot = fields_2d[:, :, -1, :]

    bc_left = fields_2d[:, :, :, 0]

    bc_right = fields_2d[:, :, :, -1]

    return (torch.mean(bc_top ** 2) + torch.mean(bc_bot ** 2) + torch.mean(bc_left ** 2) + torch.mean(bc_right ** 2)) / 4.0



def diff_x(f: torch.Tensor, dx: float) -> torch.Tensor:

    df = torch.zeros_like(f)

    df[:, :, 1:-1] = (f[:, :, 2:] - f[:, :, :-2]) / (2.0 * dx)

    df[:, :, 0] = (f[:, :, 1] - f[:, :, 0]) / dx

    df[:, :, -1] = (f[:, :, -1] - f[:, :, -2]) / dx

    return df



def diff_y(f: torch.Tensor, dy: float) -> torch.Tensor:

    df = torch.zeros_like(f)

    df[:, 1:-1, :] = (f[:, 2:, :] - f[:, :-2, :]) / (2.0 * dy)

    df[:, 0, :] = (f[:, 1, :] - f[:, 0, :]) / dy

    df[:, -1, :] = (f[:, -1, :] - f[:, -2, :]) / dy

    return df



def compute_helm_residuals(pred_fields: torch.Tensor, pred_n_ef: torch.Tensor, geom: torch.Tensor, grid_size: int=64) -> torch.Tensor:

    B, C, N = pred_fields.shape

    device = pred_fields.device

    fields_2d = pred_fields.view(B, 6, grid_size, grid_size)

    Ex = torch.complex(fields_2d[:, 0], fields_2d[:, 1])

    Ey = torch.complex(fields_2d[:, 2], fields_2d[:, 3])

    Ez = torch.complex(fields_2d[:, 4], fields_2d[:, 5])

    dx = 6e-06 / (grid_size - 1)

    dy = 4e-06 / (grid_size - 1)

    wl = geom[:, 2:3] * 7.75e-07

    wl = wl.view(B, 1, 1)

    k0 = 2.0 * 3.141592653589793 / wl

    beta = pred_n_ef.view(B, 1, 1) * k0

    beta_sq = beta ** 2

    wl_um = wl * 1000000.0

    wl_sq = wl_um ** 2

    eps_x = 4.52 + 2.1 / (1.0 - 0.088 / wl_sq)

    eps_y = 4.2 + 1.85 / (1.0 - 0.082 / wl_sq)

    eps_z = 4.35 + 1.98 / (1.0 - 0.085 / wl_sq)

    eps_xx_core = 0.5 * (eps_x + eps_z)

    eps_yy_core = eps_y

    eps_zz_core = 0.5 * (eps_x + eps_z)

    eps_xz_core = 0.5 * (eps_x - eps_z)

    n_sub = 1.45 + 0.02 * (wl - 1.55e-06) / (7.75e-07 - 1.55e-06)

    eps_sub = n_sub ** 2

    x_grid = torch.linspace(-3e-06, 3e-06, grid_size, device=device)

    y_grid = torch.linspace(-2e-06, 2e-06, grid_size, device=device)

    YY, XX = torch.meshgrid(y_grid, x_grid, indexing='ij')

    XX = XX.unsqueeze(0)

    YY = YY.unsqueeze(0)

    w_m = (geom[:, 0:1] * 1e-06).view(B, 1, 1)

    h_m = (geom[:, 1:2] * 1e-06).view(B, 1, 1)

    delta = 1e-08

    I_core = torch.sigmoid((XX + w_m / 2.0) / delta) * torch.sigmoid((w_m / 2.0 - XX) / delta) * torch.sigmoid(YY / delta) * torch.sigmoid((h_m - YY) / delta)

    I_sub = torch.sigmoid(-YY / delta)

    I_air = (1.0 - I_core - I_sub).clamp(min=0.0, max=1.0)

    eps_xx = I_core * eps_xx_core + I_sub * eps_sub + I_air

    eps_yy = I_core * eps_yy_core + I_sub * eps_sub + I_air

    eps_zz = I_core * eps_zz_core + I_sub * eps_sub + I_air

    eps_xz = I_core * eps_xz_core

    d2Ey_dxdy = diff_x(diff_y(Ey, dy), dx)

    d2Ex_dy2 = diff_y(diff_y(Ex, dy), dy)

    d2Ex_dxdy = diff_x(diff_y(Ex, dy), dx)

    d2Ey_dx2 = diff_x(diff_x(Ey, dx), dx)

    d2Ez_dx2 = diff_x(diff_x(Ez, dx), dx)

    d2Ez_dy2 = diff_y(diff_y(Ez, dy), dy)

    dEz_dx = diff_x(Ez, dx)

    dEz_dy = diff_y(Ez, dy)

    dEx_dx = diff_x(Ex, dx)

    dEy_dy = diff_y(Ey, dy)

    k0_sq = k0 ** 2

    res_x = d2Ey_dxdy - d2Ex_dy2 + 1j * beta * dEz_dx + beta_sq * Ex - k0_sq * (eps_xx * Ex + eps_xz * Ez)

    res_y = d2Ex_dxdy - d2Ey_dx2 + 1j * beta * dEz_dy + beta_sq * Ey - k0_sq * eps_yy * Ey

    res_z = -d2Ez_dx2 - d2Ez_dy2 + 1j * beta * (dEx_dx + dEy_dy) - k0_sq * (eps_zz * Ez + eps_xz * Ex)

    return torch.mean(torch.abs(res_x / k0_sq) ** 2) + torch.mean(torch.abs(res_y / k0_sq) ** 2) + torch.mean(torch.abs(res_z / k0_sq) ** 2)



def solve_quantum_cwe_rk4(z_eval: torch.Tensor, K: torch.Tensor, delta_beta: torch.Tensor, alpha: torch.Tensor, steps: int=128) -> torch.Tensor:
    def rhs(t, ns, ni, mr, mi):
        cos_db = torch.cos(delta_beta * t)
        sin_db = torch.sin(delta_beta * t)
        
        # Commutation relations introduce the '+ 1' term driving the correlation growth
        dns = -alpha[:, 1:2] * ns + 2.0 * K * (mi * cos_db - mr * sin_db)
        dni = -alpha[:, 2:3] * ni + 2.0 * K * (mi * cos_db - mr * sin_db)
        dmr = -0.5 * (alpha[:, 1:2] + alpha[:, 2:3]) * mr - K * sin_db * (ns + ni + 1.0)
        dmi = -0.5 * (alpha[:, 1:2] + alpha[:, 2:3]) * mi + K * cos_db * (ns + ni + 1.0)
        return (dns, dni, dmr, dmi)

    ns = torch.zeros_like(K)
    ni = torch.zeros_like(K)
    m_R = torch.zeros_like(K)
    m_I = torch.zeros_like(K)
    
    dt = z_eval / float(steps)
    t = torch.zeros_like(z_eval)
    
    for _ in range(steps):
        k1 = rhs(t, ns, ni, m_R, m_I)
        k2 = rhs(t + 0.5 * dt, ns + 0.5 * dt * k1[0], ni + 0.5 * dt * k1[1], m_R + 0.5 * dt * k1[2], m_I + 0.5 * dt * k1[3])
        k3 = rhs(t + 0.5 * dt, ns + 0.5 * dt * k2[0], ni + 0.5 * dt * k2[1], m_R + 0.5 * dt * k2[2], m_I + 0.5 * dt * k2[3])
        k4 = rhs(t + dt, ns + dt * k3[0], ni + dt * k3[1], m_R + dt * k3[2], m_I + dt * k3[3])
        
        ns = ns + dt / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        ni = ni + dt / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        m_R = m_R + dt / 6.0 * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        m_I = m_I + dt / 6.0 * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])
        t = t + dt
        
    return torch.cat([ns, ni, m_R, m_I], dim=-1)


def compute_quantum_cwe_residuals(z: torch.Tensor, pred_quantum_states: torch.Tensor, K: torch.Tensor, delta_beta: torch.Tensor, alpha: torch.Tensor, length_scale: float=0.005) -> dict[str, torch.Tensor]:
    ns = pred_quantum_states[:, 0:1]
    ni = pred_quantum_states[:, 1:2]
    m_R = pred_quantum_states[:, 2:3]
    m_I = pred_quantum_states[:, 3:4]
    
    ones = torch.ones_like(ns)
    
    dns_dz = torch.autograd.grad(ns, z, grad_outputs=ones, create_graph=True)[0]
    dni_dz = torch.autograd.grad(ni, z, grad_outputs=ones, create_graph=True)[0]
    dmr_dz = torch.autograd.grad(m_R, z, grad_outputs=ones, create_graph=True)[0]
    dmi_dz = torch.autograd.grad(m_I, z, grad_outputs=ones, create_graph=True)[0]
    
    cos_db = torch.cos(delta_beta * z)
    sin_db = torch.sin(delta_beta * z)
    
    res_ns = dns_dz + alpha[:, 1:2] * ns - 2.0 * K * (m_I * cos_db - m_R * sin_db)
    res_ni = dni_dz + alpha[:, 2:3] * ni - 2.0 * K * (m_I * cos_db - m_R * sin_db)
    res_mr = dmr_dz + 0.5 * (alpha[:, 1:2] + alpha[:, 2:3]) * m_R + K * sin_db * (ns + ni + 1.0)
    res_mi = dmi_dz + 0.5 * (alpha[:, 1:2] + alpha[:, 2:3]) * m_I - K * cos_db * (ns + ni + 1.0)
    
    scale = torch.as_tensor(length_scale, dtype=pred_quantum_states.dtype, device=pred_quantum_states.device)
    
    return {
        'ns': torch.mean(torch.abs(res_ns * scale) ** 2),
        'ni': torch.mean(torch.abs(res_ni * scale) ** 2),
        'mr': torch.mean(torch.abs(res_mr * scale) ** 2),
        'mi': torch.mean(torch.abs(res_mi * scale) ** 2)
    }


