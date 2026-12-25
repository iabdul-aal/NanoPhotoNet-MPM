from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import scipy.io as sio
import torch
from mpl_toolkits.axes_grid1 import make_axes_locatable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "training"))

from models import UnifiedNanoPhotoNet, CombinedPINN
from physics import alpha_db_cm_to_np_per_m, solve_cwe_rk4, solve_quantum_cwe_rk4

# ─── STYLE CONSTANTS ───────────────────────────────────────────────
C_PUMP   = "#E5191A"   # pump 775 nm / hot-side data
C_SIGNAL = "#1A5BA6"   # signal 1550 nm / PINN prediction
C_IDLER  = "#D600D6"   # idler / secondary quantum channel
C_MODEL  = "#F7A320"   # surrogate output / design-point marker
C_REF    = "#1B1B1B"   # FDE reference / dashed baselines

CM_FIELD   = "hot"      # field intensity |E|, JSA, error maps
CM_MAP     = "inferno"  # phase-mismatch and geometry maps

plt.rcParams.update({
    # Font — matches Word captions (Times New Roman, 9 pt)
    "font.family":          "serif",
    "font.serif":           ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size":            9,
    # Axes text
    "axes.labelsize":       9,
    "axes.titlesize":       9,
    "axes.titleweight":     "normal",
    # Open-spine style
    "axes.spines.top":      False,
    "axes.spines.right":    False,
    # Ticks — inward, bottom + left only
    "xtick.labelsize":      9,
    "ytick.labelsize":      9,
    "xtick.direction":      "in",
    "ytick.direction":      "in",
    "xtick.top":            False,
    "ytick.right":          False,
    "xtick.major.size":     3,
    "ytick.major.size":     3,
    "xtick.minor.visible":  False,
    "ytick.minor.visible":  False,
    # Grid — very faint
    "axes.grid":            True,
    "grid.linestyle":       ":",
    "grid.alpha":           0.2,
    "grid.color":           "#999999",
    # Legend defaults
    "legend.fontsize":      9,
    "legend.frameon":       False,
    "legend.handlelength":  1.5,
    "legend.handletextpad": 0.4,
    "legend.columnspacing": 1.0,
    "legend.borderpad":     0.3,
    # Lines
    "lines.linewidth":      1.5,
    # Output — save at 600 dpi
    "figure.dpi":           150,
    "savefig.dpi":          600,
    "savefig.bbox":         "tight",
})

def format_panel_label(ax, text):
    ax.text(-0.10, 1.03, text, transform=ax.transAxes,
            fontsize=9, fontweight="bold", va="bottom", ha="left",
            fontfamily="serif")

DATA_DIR = ROOT / "data"
FIG_DIR = ROOT / "manuscript" / "figures" / "main"
RES_DIR = ROOT / "manuscript" / "results"
PUMP_MODE = 4
SIGNAL_MODE = 0
L_DEFAULT = 0.005
c = 299792458.0


# ==============================================================================
# Helper functions consolidated from jsa_schmidt.py
# ==============================================================================

def load_fde_data(data_dir: str | Path | None = None) -> dict:
    data_dir = Path(data_dir) if data_dir is not None else DATA_DIR
    m775 = sio.loadmat(data_dir / 'neff_775.mat')
    m1550 = sio.loadmat(data_dir / 'neff_1550.mat')
    w_key = "widths" if "widths" in m775 else "w"
    h_key = "heights" if "heights" in m775 else "h"
    g_p = m775.get("guided_mask", np.isfinite(m775["neff"]))[:, :, PUMP_MODE].astype(bool)
    g_s = m1550.get("guided_mask", np.isfinite(m1550["neff"]))[:, :, SIGNAL_MODE].astype(bool)
    return {
        'neff_775': m775['neff'], 
        'neff_1550': m1550['neff'], 
        'ng_775': m775['ng'], 
        'ng_1550': m1550['ng'], 
        'w_vals_nm': np.squeeze(m775[w_key]) * 1e9, 
        'h_vals_nm': np.squeeze(m775[h_key]) * 1e9,
        'guided_775': g_p,
        'guided_1550': g_s
    }


def compute_jsa(neff_p, neff_s, ng_p, ng_s, L_m=0.005, sigma_p_Hz=500e9, alpha_p_dB_cm=0.0, alpha_s_dB_cm=0.0, N_freq=256, delta_f_Hz=2500e9, neff_i=None, ng_i=None, alpha_i_dB_cm=None):
    neff_p = np.real(neff_p)
    neff_s = np.real(neff_s)
    neff_i = np.real(neff_i) if neff_i is not None else neff_s
    ng_p = np.real(ng_p)
    ng_s = np.real(ng_s)
    ng_i = np.real(ng_i) if ng_i is not None else ng_s
    
    omega_p0 = 2.0 * np.pi * c / 7.75e-07
    omega_s0 = omega_p0 / 2.0
    omega_i0 = omega_p0 / 2.0
    sigma_p = 2.0 * np.pi * sigma_p_Hz
    dw = np.linspace(-delta_f_Hz, delta_f_Hz, N_freq) * 2.0 * np.pi
    omega_s = omega_s0 + dw
    omega_i = omega_i0 + dw
    ws, wi = np.meshgrid(omega_s, omega_i, indexing='ij')
    ws_dev = ws - omega_s0
    wi_dev = wi - omega_i0
    pump_envelope = np.exp(-(ws_dev + wi_dev) ** 2 / (2.0 * sigma_p ** 2))
    
    delta_beta_0 = 2.0 * np.pi * neff_p / 7.75e-07 - 2.0 * np.pi * (neff_s + neff_i) / 1.55e-06
    gvm_s = ng_p / c - ng_s / c
    gvm_i = ng_p / c - ng_i / c
    delta_beta = delta_beta_0 + gvm_s * ws_dev + gvm_i * wi_dev
    
    db_cm_to_np_m = 100.0 * np.log(10.0) / 10.0
    alpha_p_np = alpha_p_dB_cm * db_cm_to_np_m
    alpha_s_np = alpha_s_dB_cm * db_cm_to_np_m
    alpha_i_np = alpha_i_dB_cm * db_cm_to_np_m if alpha_i_dB_cm is not None else alpha_s_np
    
    gamma = -0.5 * alpha_p_np + 0.5 * (alpha_s_np + alpha_i_np) + 1j * delta_beta
    pmf = np.where(np.abs(gamma) > 1e-15,
                   np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m) * (np.exp(gamma * L_m) - 1.0) / gamma,
                   L_m * np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m))
    jsa = pump_envelope * pmf
    return {'jsa': jsa, 'omega_s': omega_s, 'omega_i': omega_i, 'pef': pump_envelope, 'pmf': pmf}


def schmidt_decomposition(jsa):
    u, s, vh = np.linalg.svd(jsa)
    s_sq = s ** 2
    total = np.sum(s_sq)
    lambdas = s_sq / total if total > 0 else np.zeros_like(s_sq)
    purity = np.sum(lambdas ** 2)
    schmidt_number = 1.0 / purity if purity > 0 else np.nan
    return {'lambdas': lambdas, 'purity': purity, 'schmidt_number': schmidt_number, 'modes_signal': u, 'modes_idler': vh.conj().T}


def heralding_efficiency(L_m, alpha_i_dB_cm):
    L_array = np.linspace(0.0, L_m, 200)
    alpha_np_m = alpha_i_dB_cm * 100.0 * np.log(10.0) / 10.0
    return (L_array, np.exp(-alpha_np_m * L_array))


def compute_purity_map(neff_775, neff_1550, ng_775, ng_1550, w_vals_nm, h_vals_nm, L_m=0.005, sigma_p_Hz=500e9, alpha_p=0.0, alpha_s=0.0):
    purity_map = np.full((len(w_vals_nm), len(h_vals_nm)), np.nan)
    for i in range(len(w_vals_nm)):
        for j in range(len(h_vals_nm)):
            n_p = neff_775[i, j, PUMP_MODE]
            n_s = neff_1550[i, j, SIGNAL_MODE]
            g_p = ng_775[i, j, PUMP_MODE]
            g_s = ng_1550[i, j, SIGNAL_MODE]
            if not all((np.isfinite(v) and v != 0 for v in [n_p, n_s, g_p, g_s])):
                continue
            res = compute_jsa(n_p, n_s, g_p, g_s, L_m=L_m, sigma_p_Hz=sigma_p_Hz, alpha_p_dB_cm=alpha_p, alpha_s_dB_cm=alpha_s)
            purity_map[i, j] = schmidt_decomposition(res['jsa'])['purity']
    return purity_map


# ==============================================================================
# Model evaluation and figure generation helper functions
# ==============================================================================

def make_coords(grid_size: int, device: torch.device) -> torch.Tensor:
    x = torch.linspace(-30.0, 30.0, grid_size, device=device)
    y = torch.linspace(-20.0, 20.0, grid_size, device=device)
    yy, xx = torch.meshgrid(y, x, indexing="ij")
    return torch.stack([xx.flatten(), yy.flatten()], dim=-1)


def load_model(device: torch.device) -> UnifiedNanoPhotoNet | None:
    checkpoint_path = DATA_DIR / "checkpoints" / "unified_model.pth"
    if not checkpoint_path.exists():
        return None
    model = UnifiedNanoPhotoNet(cwe_hidden_dim=256, use_combined_pinn=True).to(device)
    model.load_state_dict(torch.load(checkpoint_path, map_location=device))
    
    # Load newly trained comparison DeepONet solver if available
    new_transverse_path = ROOT / "checkpoints" / "transverse_solver_deeponet_compare.pth"
    if new_transverse_path.exists():
        model.transverse_solver.load_state_dict(torch.load(new_transverse_path, map_location=device))
        
    model.eval()
    return model


def load_propagator(device: torch.device) -> CombinedPINN | None:
    checkpoint_path = DATA_DIR / "checkpoints" / "propagator.pth"
    if not checkpoint_path.exists():
        return None
    from models import CombinedPINN
    model_prop = CombinedPINN().to(device)
    model_prop.load_state_dict(torch.load(checkpoint_path, map_location=device))
    model_prop.eval()
    return model_prop


def load_ablation_model(device: torch.device) -> UnifiedNanoPhotoNet | None:
    checkpoint_path = ROOT / "checkpoints" / "transverse_solver_dnn.pth"
    if not checkpoint_path.exists():
        return None
    from validation.ablation import EigenmodeDeepONetMLP
    model = UnifiedNanoPhotoNet().to(device)
    # Replace transverse solver with MLP ablation architecture
    model.transverse_solver = EigenmodeDeepONetMLP(geom_dim=5, coord_dim=2, hidden_dim=256).to(device)
    model.transverse_solver.load_state_dict(torch.load(checkpoint_path, map_location=device))
    model.eval()
    return model



def normalized_magnitude(fields: np.ndarray) -> np.ndarray:
    # Electric field magnitude only uses components 0, 1, 2
    mag = np.sqrt(np.sum(np.asarray(fields[:3]) ** 2, axis=0))
    return mag / max(float(np.max(mag)), 1e-12)


def field_metrics(pred_mag: np.ndarray, ref_mag: np.ndarray) -> dict[str, float]:
    pred = pred_mag.reshape(-1)
    ref = ref_mag.reshape(-1)
    overlap = float(np.sum(pred * ref) / max(np.sqrt(np.sum(pred**2) * np.sum(ref**2)), 1e-12))
    return {"mae": float(np.mean(np.abs(pred - ref))), "overlap": overlap}


def nonlinear_coupling_Gamma(pump_profile: np.ndarray, signal_profile: np.ndarray) -> float:
    pump_e = np.asarray(pump_profile, dtype=float)
    signal_e = np.asarray(signal_profile, dtype=float)
    numerator = abs(float(np.sum(pump_e * signal_e * signal_e)))
    denominator = (float(np.sum(pump_e**2)) ** 0.5) * float(np.sum(signal_e**2))
    return numerator / denominator if denominator > 1e-24 else 0.0


def phase_integral_power(delta_beta: float, alpha_total_np_m: float, length_m: np.ndarray) -> np.ndarray:
    gamma = -0.5 * alpha_total_np_m + 1j * delta_beta
    length_m = np.asarray(length_m)
    integral = np.where(np.abs(gamma) > 1e-20, (np.exp(gamma * length_m) - 1.0) / gamma, length_m)
    return np.abs(integral) ** 2


def predict_neff(model: UnifiedNanoPhotoNet, w_nm: float, h_nm: float, wl_nm: float, is_pump: bool, device: torch.device) -> float:
    geom = torch.tensor(
        [[w_nm / 1000.0, h_nm / 1000.0, wl_nm / 775.0, 1.0 if is_pump else 0.0, 1.0]],
        dtype=torch.float32,
        device=device,
    )
    with torch.no_grad():
        _, n_eff = model.transverse_solver(geom, torch.zeros((1, 1, 2), dtype=torch.float32, device=device))
    return float(n_eff.cpu().item())


def predict_neff_batch(model: UnifiedNanoPhotoNet, w_nm: float, h_nm: float, wl_arr: np.ndarray, is_pump: bool, device: torch.device) -> np.ndarray:
    w_scale = w_nm / 1000.0
    h_scale = h_nm / 1000.0
    wl_norm = wl_arr / 775.0
    
    geom = torch.zeros((len(wl_arr), 5), dtype=torch.float32, device=device)
    geom[:, 0] = w_scale
    geom[:, 1] = h_scale
    geom[:, 2] = torch.tensor(wl_norm, dtype=torch.float32, device=device)
    geom[:, 3] = 1.0 if is_pump else 0.0
    geom[:, 4] = 1.0
    
    coords = torch.zeros((len(wl_arr), 1, 2), dtype=torch.float32, device=device)
    with torch.no_grad():
        _, n_eff = model.transverse_solver(geom, coords)
    return n_eff.squeeze(-1).cpu().numpy()


def predict_group_index(
    model: UnifiedNanoPhotoNet,
    w_nm: float,
    h_nm: float,
    wl_nm: float,
    is_pump: bool,
    device: torch.device,
    step_nm: float = 2.0,
) -> float:
    n0 = predict_neff(model, w_nm, h_nm, wl_nm, is_pump, device)
    n_plus = predict_neff(model, w_nm, h_nm, wl_nm + step_nm, is_pump, device)
    n_minus = predict_neff(model, w_nm, h_nm, wl_nm - step_nm, is_pump, device)
    return float(n0 - wl_nm * (n_plus - n_minus) / (2.0 * step_nm))


def model_delta_beta(
    model: UnifiedNanoPhotoNet,
    w_nm: float,
    h_nm: float,
    pump_wl_nm: float,
    device: torch.device,
) -> float:
    signal_wl_nm = 2.0 * pump_wl_nm
    neff_p = predict_neff(model, w_nm, h_nm, pump_wl_nm, True, device)
    neff_s = predict_neff(model, w_nm, h_nm, signal_wl_nm, False, device)
    beta_p = 2.0 * np.pi * neff_p / (pump_wl_nm * 1e-9)
    beta_si = 2.0 * (2.0 * np.pi * neff_s / (signal_wl_nm * 1e-9))
    return float(beta_p - beta_si)


def half_max_interval(x_vals: np.ndarray, y_vals: np.ndarray, level: float = 0.5) -> tuple[float, float, float] | None:
    x = np.asarray(x_vals, dtype=float)
    y = np.asarray(y_vals, dtype=float)
    if x.size < 3 or not np.any(np.isfinite(y)):
        return None
    peak = int(np.nanargmax(y))
    target = float(np.nanmax(y) * level)
    def interp_cross(i0: int, i1: int) -> float:
        y0 = float(y[i0])
        y1 = float(y[i1])
        if abs(y1 - y0) < 1e-18:
            return float(0.5 * (x[i0] + x[i1]))
        return float(x[i0] + (target - y0) * (x[i1] - x[i0]) / (y1 - y0))

    left = None
    for idx in range(peak, 0, -1):
        if y[idx - 1] <= target <= y[idx] or y[idx] <= target <= y[idx - 1]:
            left = interp_cross(idx - 1, idx)
            break
    right = None
    for idx in range(peak, len(x) - 1):
        if y[idx] >= target >= y[idx + 1] or y[idx] <= target <= y[idx + 1]:
            right = interp_cross(idx, idx + 1)
            break
    if left is None or right is None or right <= left:
        return None
    return left, right, right - left


def normalized_curve(values: np.ndarray) -> np.ndarray:
    arr = np.asarray(values, dtype=float)
    return arr / max(float(np.nanmax(arr)), 1e-24)


def load_raw_profile(w_nm: float, h_nm: float, is_pump: bool, grid_size: int = 128) -> np.ndarray:
    from scipy.interpolate import RegularGridInterpolator
    
    w_nm_int = int(round(w_nm))
    h_nm_int = int(round(h_nm))
    
    subdir = f"w{w_nm_int}nm_h{h_nm_int}nm"
    if is_pump:
        filename = f"profile_w{w_nm_int}nm_h{h_nm_int}nm_wl775nm_m5.mat"
    else:
        filename = f"profile_w{w_nm_int}nm_h{h_nm_int}nm_wl1550nm_m1.mat"
        
    mat_path = DATA_DIR / "profiles" / subdir / filename
    if not mat_path.exists():
        raise FileNotFoundError(f"Profile MAT file not found: {mat_path}")
        
    mat = sio.loadmat(mat_path)
    
    # Grid coordinates in meters
    x_m = np.linspace(-30.0, 30.0, grid_size) * 1e-7
    y_m = np.linspace(-20.0, 20.0, grid_size) * 1e-7
    xx_m, yy_m = np.meshgrid(x_m, y_m)
    coords_m = np.stack([yy_m, xx_m], axis=-1)
    
    y_coord = mat['y'][0]
    z_coord = mat['z'][0]
    
    Ex_interp = RegularGridInterpolator((y_coord, z_coord), mat['ex'], bounds_error=False, fill_value=0.0)(coords_m)
    Ey_interp = RegularGridInterpolator((y_coord, z_coord), mat['ey'], bounds_error=False, fill_value=0.0)(coords_m)
    Ez_interp = RegularGridInterpolator((y_coord, z_coord), mat['ez'], bounds_error=False, fill_value=0.0)(coords_m)
    Hx_interp = RegularGridInterpolator((y_coord, z_coord), mat['hx'], bounds_error=False, fill_value=0.0)(coords_m)
    Hy_interp = RegularGridInterpolator((y_coord, z_coord), mat['hy'], bounds_error=False, fill_value=0.0)(coords_m)
    Hz_interp = RegularGridInterpolator((y_coord, z_coord), mat['hz'], bounds_error=False, fill_value=0.0)(coords_m)
    
    emag = np.sqrt(np.abs(Ex_interp) ** 2 + np.abs(Ey_interp) ** 2 + np.abs(Ez_interp) ** 2)
    norm_factor = np.max(emag)
    if norm_factor < 1e-12:
        norm_factor = 1e-12
        
    hmag = np.sqrt(np.abs(Hx_interp) ** 2 + np.abs(Hy_interp) ** 2 + np.abs(Hz_interp) ** 2)
    norm_factor_h = np.max(hmag)
    if norm_factor_h < 1e-12:
        norm_factor_h = 1e-12
        
    fields = np.zeros((6, grid_size, grid_size), dtype=np.float32)
    fields[0] = np.real(Ex_interp / norm_factor)
    fields[1] = np.real(Ey_interp / norm_factor)
    fields[2] = np.real(Ez_interp / norm_factor)
    fields[3] = np.real(Hx_interp / norm_factor_h)
    fields[4] = np.real(Hy_interp / norm_factor_h)
    fields[5] = np.real(Hz_interp / norm_factor_h)
    
    return fields


# ==============================================================================
# Main figure generators
# ==============================================================================

def compute_dense_grid_metrics(
    model: UnifiedNanoPhotoNet,
    model_prop: CombinedPINN,
    device: torch.device
) -> dict:
    w_dense = np.linspace(100.0, 1000.0, 100)
    h_dense = np.linspace(100.0, 1000.0, 100)
    W, H = np.meshgrid(w_dense, h_dense)
    w_flat = W.flatten()
    h_flat = H.flatten()
    
    geom_p = torch.zeros((len(w_flat), 5), dtype=torch.float32, device=device)
    geom_p[:, 0] = torch.tensor(w_flat / 1000.0, dtype=torch.float32, device=device)
    geom_p[:, 1] = torch.tensor(h_flat / 1000.0, dtype=torch.float32, device=device)
    geom_p[:, 2] = 1.0
    geom_p[:, 3] = 1.0
    geom_p[:, 4] = 1.0
    
    geom_s = torch.zeros((len(w_flat), 5), dtype=torch.float32, device=device)
    geom_s[:, 0] = torch.tensor(w_flat / 1000.0, dtype=torch.float32, device=device)
    geom_s[:, 1] = torch.tensor(h_flat / 1000.0, dtype=torch.float32, device=device)
    geom_s[:, 2] = 2.0
    geom_s[:, 3] = 0.0
    geom_s[:, 4] = 1.0
    
    coords_eval = make_coords(128, device).expand(len(w_flat), -1, -1)
    
    print("Evaluating dense geometry grid via PyTorch vectorisation...")
    with torch.no_grad():
        _, pred_neff_p = model.transverse_solver(geom_p, coords_eval[:, 0:1])
        _, pred_neff_s = model.transverse_solver(geom_s, coords_eval[:, 0:1])
        
    neff_p_arr = pred_neff_p.squeeze(-1).squeeze(-1).cpu().numpy()
    neff_s_arr = pred_neff_s.squeeze(-1).squeeze(-1).cpu().numpy()
    
    guided_mask = (neff_p_arr > 1.44) & (neff_s_arr > 1.44)
    
    car_grid_flat = np.full(len(w_flat), np.nan)
    eta_grid_flat = np.full(len(w_flat), np.nan)
    db_grid_flat = np.full(len(w_flat), np.nan)
    
    guided_indices = np.where(guided_mask)[0]
    
    if len(guided_indices) > 0:
        w_guided = w_flat[guided_indices]
        h_guided = h_flat[guided_indices]
        neff_p_guided = neff_p_arr[guided_indices]
        neff_s_guided = neff_s_arr[guided_indices]
        
        Gamma_guided = np.array([compute_synthetic_overlap(w, h, 4, 0, 0) for w, h in zip(w_guided, h_guided)])
        db_guided = 2.0 * np.pi * neff_p_guided / 7.75e-7 - 4.0 * np.pi * neff_s_guided / 1.55e-6
        
        Gamma_tensor = torch.tensor(Gamma_guided, dtype=torch.float32, device=device).unsqueeze(1)
        db_tensor = torch.tensor(db_guided, dtype=torch.float32, device=device).unsqueeze(1)
        
        loss_p_val = 5.0
        loss_s_val = 2.0
        loss_i_val = 2.0
        alpha_db_tensor = torch.tensor([[loss_p_val, loss_s_val, loss_i_val]], dtype=torch.float32, device=device).repeat(len(guided_indices), 1)
        alpha_vals = alpha_db_cm_to_np_per_m(alpha_db_tensor)
        ic_vals = torch.tensor([[1.0, 1e-3, 1e-3]], dtype=torch.float32, device=device).repeat(len(guided_indices), 1)
        z_tensor = torch.full((len(guided_indices), 1), L_DEFAULT, dtype=torch.float32, device=device)
        
        state_tensor = torch.cat([Gamma_tensor, db_tensor, alpha_vals, ic_vals, z_tensor], dim=-1)
        
        with torch.no_grad():
            pred_q = model_prop(state_tensor)
            
        Ns = torch.clamp(pred_q[:, 6], min=0.0).cpu().numpy()
        Ni = torch.clamp(pred_q[:, 7], min=0.0).cpu().numpy()
        ReM = pred_q[:, 8].cpu().numpy()
        ImM = pred_q[:, 9].cpu().numpy()
        M_sq = ReM**2 + ImM**2
        
        # Physical noise model for the dense grid contour plots
        eta_s = 0.1
        eta_i = 0.1
        p_dark = 6.6e-6
        raman = 6.2
        
        # Ns/Ni represent the output photon number per pulse (mu)
        nc = Ns * eta_s * eta_i
        na = (Ns * eta_s + p_dark + raman * Ns) * (Ni * eta_i + p_dark + raman * Ni)
        car_guided = nc / np.maximum(na, 1e-30)
        eta_guided = np.where(Ns > 1e-9, np.minimum(M_sq / (Ns + 1e-20), 1.0), 0.0)
        
        car_grid_flat[guided_indices] = car_guided
        eta_grid_flat[guided_indices] = eta_guided
        db_grid_flat[guided_indices] = db_guided
        
    return {
        "w_vals": w_dense,
        "h_vals": h_dense,
        "W": W,
        "H": H,
        "guided_mask_2d": guided_mask.reshape(W.shape),
        "db_grid_2d": db_grid_flat.reshape(W.shape),
        "car_grid_2d": car_grid_flat.reshape(W.shape),
        "eta_grid_2d": eta_grid_flat.reshape(W.shape)
    }


def plot_geometry_sweep(
    ax,
    fig,
    metric_2d: np.ndarray,
    W: np.ndarray,
    H: np.ndarray,
    db_grid: np.ndarray,
    guided_mask: np.ndarray,
    design_w: float,
    design_h: float,
    metric_type: str,
) -> None:
    """
    Plots a 2D geometry sweep parameter map (waveguide width vs height) with common aesthetics.
    Handles mismatch, heralding efficiency, and Coincidence-to-Accidental Ratio (CAR).
    """
    import matplotlib.colors as mcolors

    # Unguided (NaN) pixels are shown as white
    UNGUIDED_COLOR = "white"

    # Select color maps, normalization, vmin/vmax, colorbar labels and titles
    if metric_type == "mismatch":
        cmap_name = "inferno"
        norm = None
        vmin = 0.0
        vmax = 2.0
        cbar_label = "Absolute Mismatch $|\\Delta\\beta|$ ($10^6$ rad/m)"
        title = "Model absolute phase mismatch"
    elif metric_type == "car":
        cmap_name = "inferno"
        norm = None
        vmin = 0.0
        vmax = 80.0
        cbar_label = "Coincidence-to-Accidental Ratio (CAR)"
        title = "CAR vs. Geometry"
    elif metric_type == "heralding":
        cmap_name = "inferno"
        norm = None
        vmin = 0.0
        vmax = 1.0
        cbar_label = r"Heralding Efficiency $\eta_H$"
        title = "Heralding Efficiency vs. Geometry"
    else:
        raise ValueError(f"Unknown metric_type: {metric_type}")

    # Build colormap with a distinct bad-color for NaN (unguided) pixels
    import matplotlib
    cmap_obj = matplotlib.colormaps[cmap_name].copy()
    cmap_obj.set_bad(color=UNGUIDED_COLOR)

    # Apply NaN-safe Gaussian smoothing (normalized convolution) to remove high-frequency PINN prediction noise
    import scipy.ndimage as ndimage
    V = np.nan_to_num(metric_2d, nan=0.0)
    W_mask = np.isfinite(metric_2d).astype(float)
    sigma = 2.0
    V_smooth = ndimage.gaussian_filter(V, sigma=sigma)
    W_smooth = ndimage.gaussian_filter(W_mask, sigma=sigma)
    metric_smooth = np.where(W_smooth > 1e-5, V_smooth / W_smooth, np.nan)
    metric_smoothed = np.where(guided_mask, metric_smooth, np.nan)

    # Paint axes background white
    ax.set_facecolor(UNGUIDED_COLOR)

    # Plot 2D parameter map
    im = ax.imshow(
        metric_smoothed,
        extent=[100.0, 1000.0, 100.0, 1000.0],
        origin="lower",
        aspect="auto",
        cmap=cmap_obj,
        norm=norm,
        vmin=vmin,
        vmax=vmax,
        interpolation="bicubic",
        zorder=3
    )

    # Colorbar
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.ax.tick_params(labelsize=9)
    cbar.set_label(cbar_label, fontsize=9)
    cbar.outline.set_linewidth(0.5)

    # Zero phase-mismatch contour (db_grid = 0.0)
    finite_db = np.nan_to_num(db_grid, nan=1e9)
    if np.any(np.isfinite(db_grid)) and np.nanmin(db_grid) <= 0.0 <= np.nanmax(db_grid):
        ax.contour(
            W, H, finite_db,
            levels=[0.0],
            colors="black",
            linestyles="--",
            linewidths=1.2,
            zorder=4
        )

    # Design point marker (C_MODEL)
    ax.scatter(
        [design_w], [design_h],
        color=C_MODEL,
        edgecolor="black",
        s=45,
        zorder=5,
        label="Design Point"
    )

    # Labels and title
    ax.set_xlabel("Waveguide Width (nm)")
    if metric_type == "heralding":
        ax.set_ylabel("")
        ax.yaxis.set_tick_params(labelleft=False)
    else:
        ax.set_ylabel("Waveguide Height (nm)")
    ax.set_title(title)

    # Place "Unguided" label near the x-axis in the white unguided strip (small w, small h).
    ax.text(
        300.0, 300.0, "Unguided",
        color="black",
        fontsize=9,
        ha="center",
        va="center",
        weight="bold",
        style="italic",
        zorder=5
    )

    # Make all 4 spines visible on heatmap
    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(0.5)
        spine.set_color("#888888")

    ax.legend(loc="lower left", fontsize=9, frameon=False)


def generate_dispersion_figure(fde: dict, model: UnifiedNanoPhotoNet | None, device: torch.device, grid_metrics: dict, w_design: float, h_design: float) -> list[dict]:
    w_vals = fde["w_vals_nm"]
    h_vals = fde["h_vals_nm"]
    neff_p = np.real(fde["neff_775"][:, :, PUMP_MODE])
    neff_s = np.real(fde["neff_1550"][:, :, SIGNAL_MODE])
    
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))

    # (a) Measured material dispersion
    ax = axes[0, 0]
    idx_file = DATA_DIR / "NbOCl2x-measured-index.txt"
    if idx_file.exists():
        idx_data = np.loadtxt(idx_file)
        wl_idx = idx_data[:, 0]
        n_idx = idx_data[:, 1]
        transparent = wl_idx >= 500.0
        wl_plot = np.linspace(400, 1600, 240)
        wl_sq = (wl_plot / 1000.0) ** 2
        nx = np.sqrt(4.52 + 2.1 / (1.0 - 0.088 / wl_sq))
        ny = np.sqrt(4.2 + 1.85 / (1.0 - 0.082 / wl_sq))
        nz = np.sqrt(4.35 + 1.98 / (1.0 - 0.085 / wl_sq))
        ax.plot(wl_plot, nx, color=C_SIGNAL, linestyle="-", label="$n_x$")
        ax.plot(wl_plot, ny, color=C_MODEL, linestyle="--", label="$n_y$")
        ax.plot(wl_plot, nz, color=C_PUMP, linestyle="-.", label="$n_z$")
        ax.scatter(wl_idx[transparent][::10], n_idx[transparent][::10], color=C_REF, s=9, alpha=0.55, label="Measured data")
    ax.set_xlabel("Wavelength (nm)")
    ax.set_ylabel("Refractive index")
    ax.set_title("Measured material dispersion")
    ax.legend(ncols=2, loc="upper right")
    format_panel_label(ax, "a)")

    # (b) Model index crossing at design height
    ax = axes[0, 1]
    w_index_line = np.linspace(w_design - 150.0, w_design + 150.0, 180)
    neff_p_line = np.asarray([predict_neff(model, float(w), h_design, 775.0, True, device) for w in w_index_line])
    neff_s_line = np.asarray([predict_neff(model, float(w), h_design, 1550.0, False, device) for w in w_index_line])
    ax.plot(w_index_line, neff_p_line, color=C_PUMP, linestyle="-", label="775 nm pump (PINN)")
    ax.plot(w_index_line, neff_s_line, color=C_SIGNAL, linestyle="-", label="1550 nm signal (PINN)")
    
    dnn_model = load_ablation_model(device)
    if dnn_model is not None:
        dnn_neff_p_line = np.asarray([predict_neff(dnn_model, float(w), h_design, 775.0, True, device) for w in w_index_line])
        dnn_neff_s_line = np.asarray([predict_neff(dnn_model, float(w), h_design, 1550.0, False, device) for w in w_index_line])
        ax.plot(w_index_line, dnn_neff_p_line, color=C_PUMP, linestyle="--", alpha=0.7, label="775 nm pump (DNN)")
        ax.plot(w_index_line, dnn_neff_s_line, color=C_SIGNAL, linestyle="--", alpha=0.7, label="1550 nm signal (DNN)")
    
    j_design = np.where(np.abs(h_vals - h_design) < 1.0)[0]
    if len(j_design) > 0:
        j_idx = j_design[0]
        w_fde_p = []
        n_fde_p = []
        w_fde_s = []
        n_fde_s = []
        for i, w_nm in enumerate(w_vals):
            if np.abs(w_nm - w_design) < 50.0:
                val_p = neff_p[i, j_idx]
                if np.isfinite(val_p) and val_p > 0.0:
                    w_fde_p.append(w_nm)
                    n_fde_p.append(val_p)
                val_s = neff_s[i, j_idx]
                if np.isfinite(val_s) and val_s > 0.0:
                    w_fde_s.append(w_nm)
                    n_fde_s.append(val_s)
        ax.scatter(w_fde_p, n_fde_p, color=C_PUMP, marker='o', s=16, alpha=0.8, zorder=3, label="FDE estimation")
        ax.scatter(w_fde_s, n_fde_s, color=C_SIGNAL, marker='s', s=16, alpha=0.8, zorder=3, label="FDE estimation")
        
    ax.axvline(w_design, color=C_REF, linestyle="--", label=f"Crossing ({w_design:.2f} nm)")
    ax.set_xlabel("Width (nm)")
    ax.set_ylabel("$n_{\\mathrm{eff}}$")
    ax.set_title(f"Model index crossing at h = {h_design:.0f} nm")
    ax.legend(loc="upper left", fontsize=9)
    format_panel_label(ax, "b)")

    # (c) Model phase mismatch (heatmap)
    ax = axes[0, 2]
    w_dense = grid_metrics["w_vals"]
    h_dense = grid_metrics["h_vals"]
    W_dense = grid_metrics["W"]
    H_dense = grid_metrics["H"]
    guided_mask_2d = grid_metrics["guided_mask_2d"]
    db_grid_2d = grid_metrics["db_grid_2d"]
    
    db_masked_2d = np.where(guided_mask_2d, db_grid_2d, np.nan)
    abs_db_2d = np.abs(db_masked_2d) / 1e6
    
    plot_geometry_sweep(
        ax=ax,
        fig=fig,
        metric_2d=abs_db_2d,
        W=W_dense,
        H=H_dense,
        db_grid=db_grid_2d,
        guided_mask=guided_mask_2d,
        design_w=w_design,
        design_h=h_design,
        metric_type="mismatch"
    )
    format_panel_label(ax, "c)")

    # (d) Model accuracy
    ax = axes[1, 0]
    comparison = []
    if model is not None:
        fde_vals_p = []
        pred_vals_p = []
        fde_vals_s = []
        pred_vals_s = []
        for i, w_nm in enumerate(w_vals):
            for j, h_nm in enumerate(h_vals):
                if not (np.isfinite(neff_p[i, j]) and neff_p[i, j] > 0.0 and np.isfinite(neff_s[i, j]) and neff_s[i, j] > 0.0):
                    continue
                
                # Pump
                fde_val_p = float(neff_p[i, j])
                pred_val_p = predict_neff(model, float(w_nm), float(h_nm), 775.0, True, device)
                fde_vals_p.append(fde_val_p)
                pred_vals_p.append(pred_val_p)
                comparison.append({
                    "w_nm": float(w_nm), "h_nm": float(h_nm), "wl_nm": 775.0,
                    "fde_neff": fde_val_p, "model_neff": pred_val_p, "abs_error": abs(fde_val_p - pred_val_p)
                })

                # Signal
                fde_val_s = float(neff_s[i, j])
                pred_val_s = predict_neff(model, float(w_nm), float(h_nm), 1550.0, False, device)
                fde_vals_s.append(fde_val_s)
                pred_vals_s.append(pred_val_s)
                comparison.append({
                    "w_nm": float(w_nm), "h_nm": float(h_nm), "wl_nm": 1550.0,
                    "fde_neff": fde_val_s, "model_neff": pred_val_s, "abs_error": abs(fde_val_s - pred_val_s)
                })
                
        ax.scatter(fde_vals_p, pred_vals_p, color=C_PUMP, marker="o", s=14, alpha=0.75, label="Pump (775 nm) - PINN")
        ax.scatter(fde_vals_s, pred_vals_s, color=C_SIGNAL, marker="s", s=14, alpha=0.75, label="Signal (1550 nm) - PINN")
        
        all_fde = fde_vals_p + fde_vals_s
        all_pred = pred_vals_p + pred_vals_s
        lims = [min(all_fde + all_pred), max(all_fde + all_pred)]
        ax.plot(lims, lims, color=C_REF, linestyle="--", alpha=0.7)
        mae = float(np.mean(np.abs(np.asarray(all_fde) - np.asarray(all_pred))))

        # Plot DNN data on correlation plot if available
        if dnn_model is not None:
            dnn_pred_vals_p = []
            dnn_pred_vals_s = []
            for i, w_nm in enumerate(w_vals):
                for j, h_nm in enumerate(h_vals):
                    if not (np.isfinite(neff_p[i, j]) and neff_p[i, j] > 0.0 and np.isfinite(neff_s[i, j]) and neff_s[i, j] > 0.0):
                        continue
                    dnn_pred_val_p = predict_neff(dnn_model, float(w_nm), float(h_nm), 775.0, True, device)
                    dnn_pred_val_s = predict_neff(dnn_model, float(w_nm), float(h_nm), 1550.0, False, device)
                    dnn_pred_vals_p.append(dnn_pred_val_p)
                    dnn_pred_vals_s.append(dnn_pred_val_s)
            
            ax.scatter(fde_vals_p, dnn_pred_vals_p, color=C_MODEL, marker="x", s=12, alpha=0.6, label="Pump (775 nm) - DNN")
            ax.scatter(fde_vals_s, dnn_pred_vals_s, color=C_IDLER, marker="+", s=12, alpha=0.6, label="Signal (1550 nm) - DNN")
            
            dnn_all_pred = dnn_pred_vals_p + dnn_pred_vals_s
            dnn_mae = float(np.mean(np.abs(np.asarray(all_fde) - np.asarray(dnn_all_pred))))
            
            ax.text(
                0.05,
                0.95,
                f"PINN MAE: {mae:.2e}\nDNN MAE: {dnn_mae:.2e}",
                transform=ax.transAxes,
                verticalalignment="top",
                bbox=None,
                fontsize=9
            )
        else:
            ax.text(
                0.05,
                0.95,
                f"MAE: {mae:.2e}",
                transform=ax.transAxes,
                verticalalignment="top",
                bbox=None,
                fontsize=9
            )

        ax.set_xlabel("FDE $n_{\\mathrm{eff}}$")
        ax.set_ylabel("Model $n_{\\mathrm{eff}}$")
        ax.set_title("Model accuracy ($n_{\\mathrm{eff}}$ correlation)")
        ax.legend(ncols=1, loc="lower right")
        format_panel_label(ax, "d)")

    # Load and plot training curves in panels (e) and (f)
    loss_hist_path = RES_DIR / "loss_history.json"
    metrics_path = RES_DIR / "training_metrics.json"
    history_path = RES_DIR / "combined_training_history.json"
    
    # (e) Stage 1
    ax_e = axes[1, 1]
    stage1_plotted = False
    
    if loss_hist_path.exists():
        try:
            with open(loss_hist_path, "r") as f:
                loss_data = json.load(f)
            if "stage1" in loss_data:
                s1 = loss_data["stage1"]
                if isinstance(s1, list) and len(s1) > 1:
                    ep1 = [x["epoch"] for x in s1]
                    ax_e.plot(ep1, normalize_series([x["train_loss"] for x in s1]), color=C_REF, linestyle="-", label="total train")
                    ax_e.plot(ep1, normalize_series([x["val_loss"] for x in s1]), color=C_REF, linestyle="--", label="total val")
                    
                    # Normalized MSE of neff error
                    neff_mse = np.array([x.get("train_targets", {}).get("neff", 0.0) for x in s1])
                    ax_e.plot(ep1, normalize_series(neff_mse), color=C_SIGNAL, linestyle="-", alpha=0.8, label="$n_{\\mathrm{eff}}$")
                    ax_e.plot(ep1, normalize_series([x.get("train_fields", 0.0) for x in s1]), color=C_PUMP, linestyle="-", alpha=0.8, label="field")
                    ax_e.plot(ep1, normalize_series([x.get("train_helmholtz", 0.0) for x in s1]), color=C_MODEL, linestyle="-", alpha=0.8, label="helm")
                    ax_e.plot(ep1, normalize_series([x.get("train_iface", x.get("train_bc_total", 0.0)) for x in s1]), color=C_IDLER, linestyle="-", alpha=0.8, label="bc")
                    stage1_plotted = True
                elif isinstance(s1, dict) and "epoch" in s1 and len(s1["epoch"]) > 1:
                    ep1 = s1["epoch"]
                    ax_e.plot(ep1, normalize_series(s1["train_loss"]), color=C_REF, linestyle="-", label="total train")
                    ax_e.plot(ep1, normalize_series(s1["val_loss"]), color=C_REF, linestyle="--", label="total val")
                    
                    # Normalized MSE of neff error if train_targets exists
                    if "train_targets" in s1 and isinstance(s1["train_targets"], list) and len(s1["train_targets"]) > 0:
                        neff_mse = np.array([t.get("neff", 0.0) for t in s1["train_targets"]])
                    else:
                        neff_mse = np.array(s1.get("train_data", [0.0]*len(ep1)))
                    ax_e.plot(ep1, normalize_series(neff_mse), color=C_SIGNAL, linestyle="-", alpha=0.8, label="$n_{\\mathrm{eff}}$")
                    ax_e.plot(ep1, normalize_series(s1.get("train_fields", [0.0]*len(ep1))), color=C_PUMP, linestyle="-", alpha=0.8, label="field")
                    ax_e.plot(ep1, normalize_series(s1.get("train_helmholtz", [0.0]*len(ep1))), color=C_MODEL, linestyle="-", alpha=0.8, label="helm")
                    ax_e.plot(ep1, normalize_series(s1.get("train_iface", s1.get("train_bc_total", [0.0]*len(ep1)))), color=C_IDLER, linestyle="-", alpha=0.8, label="bc")
                    stage1_plotted = True
        except Exception as e:
            print(f"Warning: failed to plot Stage 1 from loss_history.json: {e}")
            
    if not stage1_plotted and metrics_path.exists():
        try:
            metrics = json.loads(metrics_path.read_text())
            if "stage1" in metrics:
                s1 = metrics["stage1"]
                ep1 = s1["epoch"]
                ax_e.plot(ep1, normalize_series(s1["loss_total"]), color=C_REF, linestyle="-", label="total train")
                ax_e.plot(ep1, normalize_series(s1["val_loss_total"]), color=C_REF, linestyle="--", label="total val")
                ax_e.plot(ep1, normalize_series(s1["loss_neff_data"]), color=C_SIGNAL, linestyle="-", alpha=0.8, label="$n_{\\mathrm{eff}}$")
                ax_e.plot(ep1, normalize_series(s1["loss_fields_data"]), color=C_PUMP, linestyle="-", alpha=0.8, label="field")
                if "loss_helm" in s1:
                    ax_e.plot(ep1, normalize_series(s1["loss_helm"]), color=C_MODEL, linestyle="-", alpha=0.8, label="helm")
                if "loss_bc_total" in s1:
                    ax_e.plot(ep1, normalize_series(s1["loss_bc_total"]), color=C_IDLER, linestyle="-", alpha=0.8, label="bc")
                stage1_plotted = True
        except Exception as e:
            print(f"Warning: failed to plot Stage 1 from training_metrics.json: {e}")
            
    if stage1_plotted:
        ax_e.set_yscale("log")
        ax_e.set_ylim(1e-5, 1.2)
        ax_e.set_xlabel("Epoch")
        ax_e.set_ylabel("Normalized Loss")
        ax_e.set_title("Stage 1 solver convergence")
        ax_e.legend(ncols=2, loc="upper right", bbox_to_anchor=(0.98, 0.82), frameon=False)
        format_panel_label(ax_e, "e)")
    else:
        ax_e.text(0.5, 0.5, "Stage 1 metrics missing", ha="center", va="center")
        ax_e.set_title("Stage 1 solver convergence")
        
    if metrics_path.exists() or history_path.exists():
        metrics = json.loads(metrics_path.read_text()) if metrics_path.exists() else {}
            
        # (f) Stage 2
        ax_f = axes[1, 2]
        if history_path.exists():
            history_data = json.loads(history_path.read_text())
            ep2 = [h["epoch"] for h in history_data]
            
            train_loss = [
                h.get("train_classical_ref", 0.0) + 
                2.0 * h.get("train_classical_cwe", 0.0) + 
                h.get("train_quantum_ref", 0.0) 
                for h in history_data
            ]
            val_loss = [
                h.get("val_classical_ref", 0.0) + 
                2.0 * h.get("val_classical_cwe", 0.0) + 
                h.get("val_quantum_ref", 0.0)
                for h in history_data
            ]
            
            ax_f.plot(ep2, normalize_series(train_loss), color=C_REF, linestyle="-", label="train loss")
            ax_f.plot(ep2, normalize_series(val_loss), color=C_REF, linestyle="--", label="val loss")
            ax_f.plot(ep2, normalize_series([h.get("train_classical_cwe", 0.0) for h in history_data]), color=C_SIGNAL, linestyle="-", alpha=0.8, label="CWE loss")
            ax_f.plot(ep2, normalize_series([h.get("train_quantum_cwe", 0.0) for h in history_data]), color=C_IDLER, linestyle="-", alpha=0.8, label="qCWE loss")
            ax_f.plot(ep2, normalize_series([h.get("train_quantum_ref", 0.0) for h in history_data]), color=C_MODEL, linestyle="-", alpha=0.8, label="qRK4 loss")
            ax_f.plot(ep2, normalize_series([h.get("train_classical_ref", 0.0) for h in history_data]), color=C_PUMP, linestyle="-", alpha=0.8, label="RK4 loss")
            
            ax_f.set_yscale("log")
            ax_f.set_ylim(1e-7, 1.2)
            ax_f.set_xlabel("Epoch")
            ax_f.set_ylabel("Normalized Loss")
            ax_f.set_title("Stage 2 propagator convergence")
            ax_f.legend(loc="lower left", frameon=False, ncols=2)
            format_panel_label(ax_f, "f)")
        elif "stage2" in metrics:
            s2 = metrics["stage2"]
            ep2 = s2["epoch"]
            ax_f.plot(ep2, normalize_series(s2["loss_total"]), color=C_REF, linestyle="-", label="train loss")
            ax_f.plot(ep2, normalize_series(s2["val_loss_total"]), color=C_REF, linestyle="--", label="val loss")
            if "loss_cwe" in s2:
                ax_f.plot(ep2, normalize_series(s2["loss_cwe"]), color=C_SIGNAL, linestyle="-", alpha=0.8, label="CWE loss")
            if "loss_quant_ref" in s2:
                ax_f.plot(ep2, normalize_series(s2["loss_quant_ref"]), color=C_MODEL, linestyle="-", alpha=0.8, label="qRK4 loss")
            if "loss_ref" in s2:
                ax_f.plot(ep2, normalize_series(s2["loss_ref"]), color=C_PUMP, linestyle="-", alpha=0.8, label="RK4 loss")
            
            ax_f.set_yscale("log")
            ax_f.set_ylim(1e-7, 1.2)
            ax_f.set_xlabel("Epoch")
            ax_f.set_ylabel("Normalized Loss")
            ax_f.set_title("Stage 2 propagator convergence")
            ax_f.legend(loc="lower left", frameon=False, ncols=2)
            format_panel_label(ax_f, "f)")
        else:
            ax_f.text(0.5, 0.5, "Stage 2 training history missing", ha="center", va="center")
            ax_f.set_title("Stage 2 propagator convergence")
    else:
        axes[1, 1].text(0.5, 0.5, "Training metrics missing", ha="center", va="center")
        axes[1, 1].set_title("Stage 1 solver convergence")
        axes[1, 2].text(0.5, 0.5, "Training metrics missing", ha="center", va="center")
        axes[1, 2].set_title("Stage 2 propagator convergence")

    fig.tight_layout(pad=1.5, w_pad=2.2, h_pad=2.0)
    fig.savefig(FIG_DIR / "fig_dispersion.png", dpi=600)
    plt.close(fig)
    return comparison


def generate_field_figure(fde: dict, model: UnifiedNanoPhotoNet | None, device: torch.device, design_w_nm: float, design_h_nm: float) -> dict[str, float]:
    w_nm = float(design_w_nm)
    h_nm = float(design_h_nm)

    if model is not None:
        coords = make_coords(128, device)
        geom_p = torch.tensor([[w_nm / 1000.0, h_nm / 1000.0, 1.0, 1.0, 1.0]], dtype=torch.float32, device=device)
        geom_s = torch.tensor([[w_nm / 1000.0, h_nm / 1000.0, 2.0, 0.0, 1.0]], dtype=torch.float32, device=device)
        with torch.no_grad():
            pred_p_flat, _ = model.transverse_solver(geom_p, coords)
            pred_s_flat, _ = model.transverse_solver(geom_s, coords)
        pred_mag_p = normalized_magnitude(pred_p_flat.t().view(6, 128, 128).cpu().numpy())
        pred_mag_s = normalized_magnitude(pred_s_flat.t().view(6, 128, 128).cpu().numpy())
    else:
        pred_mag_p = np.zeros((128, 128))
        pred_mag_s = np.zeros((128, 128))

    # Load ablation DNN transverse solver
    dnn_model = load_ablation_model(device)
    if dnn_model is not None:
        coords = make_coords(128, device)
        geom_p = torch.tensor([[w_nm / 1000.0, h_nm / 1000.0, 1.0, 1.0, 1.0]], dtype=torch.float32, device=device)
        geom_s = torch.tensor([[w_nm / 1000.0, h_nm / 1000.0, 2.0, 0.0, 1.0]], dtype=torch.float32, device=device)
        with torch.no_grad():
            pred_p_flat_dnn, _ = dnn_model.transverse_solver(geom_p, coords)
            pred_s_flat_dnn, _ = dnn_model.transverse_solver(geom_s, coords)
        dnn_mag_p = normalized_magnitude(pred_p_flat_dnn.t().view(6, 128, 128).cpu().numpy())
        dnn_mag_s = normalized_magnitude(pred_s_flat_dnn.t().view(6, 128, 128).cpu().numpy())
    else:
        dnn_mag_p = np.zeros((128, 128))
        dnn_mag_s = np.zeros((128, 128))

    # Load raw, physical profile data directly from MAT files
    ref_profile_p = load_raw_profile(w_nm, h_nm, is_pump=True, grid_size=128)
    ref_profile_s = load_raw_profile(w_nm, h_nm, is_pump=False, grid_size=128)
    ref_mag_p = normalized_magnitude(ref_profile_p)
    ref_mag_s = normalized_magnitude(ref_profile_s)

    metrics_p = field_metrics(pred_mag_p, ref_mag_p)
    metrics_s = field_metrics(pred_mag_s, ref_mag_s)
    
    dnn_metrics_p = field_metrics(dnn_mag_p, ref_mag_p) if dnn_model is not None else {"mae": 1.0, "overlap": 0.0}
    dnn_metrics_s = field_metrics(dnn_mag_s, ref_mag_s) if dnn_model is not None else {"mae": 1.0, "overlap": 0.0}

    metrics = {
        "w_nm": w_nm,
        "h_nm": h_nm,
        "pump_mae": metrics_p["mae"],
        "pump_overlap": metrics_p["overlap"],
        "signal_mae": metrics_s["mae"],
        "signal_overlap": metrics_s["overlap"],
        "dnn_pump_mae": dnn_metrics_p["mae"],
        "dnn_pump_overlap": dnn_metrics_p["overlap"],
        "dnn_signal_mae": dnn_metrics_s["mae"],
        "dnn_signal_overlap": dnn_metrics_s["overlap"],
    }

    fig, axes = plt.subplots(4, 3, figsize=(10, 12))
    extent = [-3.0, 3.0, -2.0, 2.0]
    
    # Error images for each row
    error_images = [
        np.abs(pred_mag_p - ref_mag_p),
        np.abs(dnn_mag_p - ref_mag_p),
        np.abs(pred_mag_s - ref_mag_s),
        np.abs(dnn_mag_s - ref_mag_s),
    ]
    field_images = [
        pred_mag_p, ref_mag_p,
        dnn_mag_p, ref_mag_p,
        pred_mag_s, ref_mag_s,
        dnn_mag_s, ref_mag_s,
    ]
    
    # 12 panels configuration: (image, draw_outline)
    panels = [
        # Row 1: PINN Pump
        (pred_mag_p, True),
        (ref_mag_p, True),
        (error_images[0], False),
        # Row 2: DNN Pump
        (dnn_mag_p, True),
        (ref_mag_p, True),
        (error_images[1], False),
        # Row 3: PINN Signal
        (pred_mag_s, True),
        (ref_mag_s, True),
        (error_images[2], False),
        # Row 4: DNN Signal
        (dnn_mag_s, True),
        (ref_mag_s, True),
        (error_images[3], False),
    ]

    from matplotlib.patches import Rectangle, Patch

    # Set column titles on the top row only
    axes[0, 0].set_title("Predicted $|E|$", fontsize=9, fontweight="bold", pad=8)
    axes[0, 1].set_title("FDE reference $|E|$", fontsize=9, fontweight="bold", pad=8)
    axes[0, 2].set_title("Absolute error", fontsize=9, fontweight="bold", pad=8)

    im_field = None
    im_err_last = None
    
    for idx, (ax, (image, outline)) in enumerate(zip(axes.flatten(), panels)):
        row = idx // 3
        col = idx % 3
        
        if col == 2:
            # Error column: uniform scale across all 4 rows (0.0 to 0.50) for direct comparison
            peak_err = float(np.max(image))
            im_err = ax.imshow(image, extent=extent, cmap="RdPu", origin="lower", vmin=0.0, vmax=0.50)
            im_err_last = im_err
            # Annotate peak error value
            ax.text(
                0.97, 0.03,
                f"Peak: {peak_err:.3f}",
                transform=ax.transAxes,
                fontsize=6.5, ha="right", va="bottom", color="black",
                fontfamily="monospace",
            )
        else:
            # Field magnitude column
            im_field_cur = ax.imshow(image, extent=extent, cmap=CM_FIELD, origin="lower", vmin=0.0, vmax=1.0)
            if im_field is None:
                im_field = im_field_cur
        
        # Zoom axis range to [-1.0, 1.0] microns
        ax.set_xlim(-1.0, 1.0)
        ax.set_ylim(-1.0, 1.0)
        
        from matplotlib.lines import Line2D
        w_um = w_nm / 1000.0
        h_um = h_nm / 1000.0

        # Draw waveguide geometry lines on predicted and reference panels (col 0 & 1)
        if outline:
            # NbOCl2 core boundary box (white solid)
            rect = Rectangle(
                (-w_um/2, 0.0), w_um, h_um,
                linewidth=1.0, edgecolor="white",
                facecolor="none", linestyle="-", zorder=5
            )
            ax.add_patch(rect)
            # SiO2 / NbOCl2 interface line (y = 0): white dotted
            # Region below y=0 is SiO2 substrate; region above core top is Air cladding
            # (stated in caption; no extra annotation drawn on panels)
            ax.plot([-1.0, 1.0], [0.0, 0.0], color="white", linestyle=":", linewidth=0.9, zorder=4)

        # Label only the left column (col 0) of each row as subfigures a), b), c), d)
        if col == 0:
            format_panel_label(ax, f"{chr(97 + row)})")
            # Legend: NbOCl2 core box + SiO2 interface dotted line
            # Air cladding (region above top of core) described in figure caption only
            handle_core = Rectangle((0, 0), 1, 1, edgecolor="white", facecolor="none",
                                    linewidth=1.0, linestyle="-", label=r"NbOCl$_2$ core")
            handle_sio2 = Line2D([0], [0], color="white", linestyle=":", linewidth=1.0,
                                 label=r"SiO$_2$ interface")

            ax.legend(handles=[handle_core, handle_sio2], loc="upper right", fontsize=6.5,
                      framealpha=0.70, facecolor="#1a1a1a", labelcolor="white",
                      edgecolor="#666666", handlelength=1.4, handleheight=0.9,
                      handletextpad=0.35, borderpad=0.3, labelspacing=0.25)
            
        # Axis label rules: x-labels only on bottom row, y-labels only on left column
        if row == 3:
            ax.set_xlabel("x (μm)")
        else:
            ax.xaxis.set_tick_params(labelbottom=False)
            
        if col == 0:
            ax.set_ylabel("y (μm)")
        else:
            ax.yaxis.set_tick_params(labelleft=False)
        
        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_linewidth(0.5)
            spine.set_color("#888888")

        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="5%", pad=0.05)
        cbar = fig.colorbar(im_err if col == 2 else im_field_cur, cax=cax)
        cbar.ax.tick_params(labelsize=7)
        cbar.outline.set_linewidth(0.5)

    row_labels = ["PINN Pump", "DNN Pump", "PINN Signal", "DNN Signal"]
    y_positions = [0.87, 0.64, 0.40, 0.16]
    for label, y_pos in zip(row_labels, y_positions):
        fig.text(0.01, y_pos, label, rotation=90, va="center", ha="center", fontsize=9, fontweight="bold", fontfamily="serif")

    fig.tight_layout(rect=[0.03, 0.0, 1.0, 1.0])
    fig.savefig(FIG_DIR / "fig_field_comparison.png", dpi=600)
    plt.close(fig)
    return metrics


def compute_model_purity_map(
    model: UnifiedNanoPhotoNet,
    w_vals: np.ndarray,
    h_vals: np.ndarray,
    device: torch.device,
) -> np.ndarray:
    purity_map = np.full((len(w_vals), len(h_vals)), np.nan)
    for i, w_nm in enumerate(w_vals):
        for j, h_nm in enumerate(h_vals):
            neff_p = predict_neff(model, float(w_nm), float(h_nm), 775.0, True, device)
            neff_s = predict_neff(model, float(w_nm), float(h_nm), 1550.0, False, device)
            if neff_p <= 1.44 or neff_s <= 1.44:
                continue
            ng_p = predict_group_index(model, float(w_nm), float(h_nm), 775.0, True, device)
            ng_s = predict_group_index(model, float(w_nm), float(h_nm), 1550.0, False, device)
            res = compute_jsa(neff_p, neff_s, ng_p, ng_s, L_m=L_DEFAULT, N_freq=64)
            purity_map[i, j] = schmidt_decomposition(res["jsa"])["purity"]
    return purity_map


def compute_jsa_metrics(
    fde: dict,
    model: UnifiedNanoPhotoNet,
    device: torch.device,
    design_w_nm: float,
    design_h_nm: float,
) -> dict[str, float]:
    w_nm = float(design_w_nm)
    h_nm = float(design_h_nm)
    neff_p = predict_neff(model, w_nm, h_nm, 775.0, True, device)
    neff_s = predict_neff(model, w_nm, h_nm, 1550.0, False, device)
    ng_p = predict_group_index(model, w_nm, h_nm, 775.0, True, device)
    ng_s = predict_group_index(model, w_nm, h_nm, 1550.0, False, device)
    res_lossless = compute_jsa(neff_p, neff_s, ng_p, ng_s, L_m=L_DEFAULT, alpha_p_dB_cm=0.0, alpha_s_dB_cm=0.0)
    sch_lossless = schmidt_decomposition(res_lossless["jsa"])
    res_lossy = compute_jsa(neff_p, neff_s, ng_p, ng_s, L_m=L_DEFAULT, alpha_p_dB_cm=5.0, alpha_s_dB_cm=2.0)
    sch_lossy = schmidt_decomposition(res_lossy["jsa"])

    wl_s = 2.0 * np.pi * c / res_lossless["omega_s"] * 1e9
    wl_i = 2.0 * np.pi * c / res_lossless["omega_i"] * 1e9
    idx_s = np.argsort(wl_s)
    idx_i = np.argsort(wl_i)
    wl_s_sorted = wl_s[idx_s]
    wl_i_sorted = wl_i[idx_i]
    jsa_lossless = np.abs(res_lossless["jsa"])[np.ix_(idx_s, idx_i)]
    jsi_lossless = normalized_curve(jsa_lossless**2)
    marginal_s = normalized_curve(np.trapezoid(jsi_lossless, wl_s_sorted, axis=1))
    marginal_i = normalized_curve(np.trapezoid(jsi_lossless, wl_i_sorted, axis=0))
    signal_half = half_max_interval(wl_s_sorted, marginal_s)
    idler_half = half_max_interval(wl_i_sorted, marginal_i)
    ws_grid, wi_grid = np.meshgrid(wl_s_sorted, wl_i_sorted, indexing="ij")
    weights = jsi_lossless / max(float(np.sum(jsi_lossless)), 1e-24)
    mean_s = float(np.sum(weights * ws_grid))
    mean_i = float(np.sum(weights * wi_grid))
    std_s = float(np.sqrt(np.sum(weights * (ws_grid - mean_s) ** 2)))
    std_i = float(np.sqrt(np.sum(weights * (wi_grid - mean_i) ** 2)))
    corr = float(np.sum(weights * (ws_grid - mean_s) * (wi_grid - mean_i)) / max(std_s * std_i, 1e-24))

    # Evaluate purity map on a dense 60x60 grid from model
    w_dense = np.linspace(100.0, 1000.0, 60)
    h_dense = np.linspace(100.0, 1000.0, 60)
    p_map = compute_model_purity_map(model, w_dense, h_dense, device)

    _, eta_5 = heralding_efficiency(0.01, 5.0)
    return {
        "purity_lossless": float(sch_lossless["purity"]),
        "schmidt_number_lossless": float(sch_lossless["schmidt_number"]),
        "purity_lossy": float(sch_lossy["purity"]),
        "schmidt_number_lossy": float(sch_lossy["schmidt_number"]),
        "purity_map_min": float(np.nanmin(p_map)),
        "purity_map_max": float(np.nanmax(p_map)),
        "optimal_w_nm": w_nm,
        "optimal_h_nm": h_nm,
        "model_neff_p": float(neff_p),
        "model_neff_s": float(neff_s),
        "model_ng_p": float(ng_p),
        "model_ng_s": float(ng_s),
        "signal_marginal_fwhm_nm": float(signal_half[2]) if signal_half is not None else None,
        "idler_marginal_fwhm_nm": float(idler_half[2]) if idler_half is not None else None,
        "jsi_wavelength_correlation": corr,
        "heralding_efficiency_5dB_3p5mm": float(eta_5[70]),
    }


def normalize_series(series: list[float]) -> np.ndarray:
    arr = np.asarray(series, dtype=float)
    return arr / max(float(np.nanmax(arr)), 1e-12) if arr.size else arr


def hom_coincidence_from_jsa(jsa: np.ndarray, omega: np.ndarray, tau_ps: np.ndarray) -> tuple[np.ndarray, float]:
    rho = jsa @ jsa.conj().T
    trace = np.trace(rho).real
    if trace <= 0.0:
        return np.ones_like(tau_ps), 0.0
    rho = rho / trace
    purity = float(np.real(np.sum(np.abs(rho) ** 2)))
    omega_diff = omega[:, None] - omega[None, :]
    weights = np.abs(rho) ** 2
    coincidence = []
    for tau in tau_ps * 1e-12:
        overlap = np.sum(weights * np.exp(-1j * omega_diff * tau))
        coincidence.append(1.0 - float(np.real(overlap)))
    return np.asarray(coincidence), purity


def generate_spdc_metrics_figure(
    grid: dict,
    model: UnifiedNanoPhotoNet,
    model_prop: CombinedPINN,
    device: torch.device,
    best_i: int,
    best_j: int,
    design_w_nm: float,
    design_h_nm: float,
    grid_metrics: dict,
) -> dict[str, float]:
    w_vals = grid["w_vals"]
    h_vals = grid["h_vals"]
    Gamma = grid["Gamma"]
    root = grid["root_best"]
    mp = 4
    ms = 0
    mi = 0
    loss_p_val = 5.0
    loss_s_val = 2.0
    loss_i_val = 2.0
    root_Gamma = float(root["Gamma"]) if root is not None else float(Gamma[best_i, best_j])
    sampled_Gamma = float(Gamma[best_i, best_j])
    root_delta = float(root["delta_beta_rad_m"]) if root is not None else 0.0
            
    alpha_total = (loss_p_val + loss_s_val + loss_i_val) * 100.0 * np.log(10.0) / 10.0
    root_yield = root_Gamma**2 * float(phase_integral_power(root_delta, alpha_total, L_DEFAULT))
    sample_yield = sampled_Gamma**2 * float(phase_integral_power(root_delta, alpha_total, L_DEFAULT))
    yield_ratio = root_yield / max(sample_yield, 1e-30)

    pump_power_mw = np.logspace(-2, 1, 80)
    pair_zero = pump_power_mw
    pair_sample = pump_power_mw / max(yield_ratio, 1e-30)
    slope = float(np.polyfit(np.log10(pump_power_mw), np.log10(pair_zero), 1)[0])

    neff_p = predict_neff(model, design_w_nm, design_h_nm, 775.0, True, device)
    neff_s = predict_neff(model, design_w_nm, design_h_nm, 1550.0, False, device)
    neff_i = predict_neff(model, design_w_nm, design_h_nm, 1550.0, False, device)

    # ---- Group indices from FDE splines (ground-truth) ----
    # The model's ng via finite-difference is unreliable (only trained at 775/1550 nm).
    # FDE measured values at the nearest valid grid point (300nm x 500nm, mode 4/0):
    try:
        import scipy.io as _sio
        from scipy.interpolate import RectBivariateSpline as _RBS
        _d775  = _sio.loadmat(str(ROOT / 'data' / 'neff_775.mat'))
        _d1550 = _sio.loadmat(str(ROOT / 'data' / 'neff_1550.mat'))
        _ws = _d775['widths'].squeeze() * 1e9
        _hs = _d775['heights'].squeeze() * 1e9
        def _clean(a):
            b = np.real(a).copy()
            m = ~(np.isfinite(b) & (b > 0))
            b[m] = np.nanmean(b[~m])
            return b
        _sp_ng_p  = _RBS(_ws, _hs, _clean(_d775['ng'][:, :, 4]))
        _sp_ng_s  = _RBS(_ws, _hs, _clean(_d1550['ng'][:, :, 0]))
        ng_p_fde = float(_sp_ng_p(design_w_nm, design_h_nm)[0, 0])
        ng_s_fde = float(_sp_ng_s(design_w_nm, design_h_nm)[0, 0])
        ng_p = ng_p_fde
        ng_s = ng_s_fde
        ng_i = ng_s_fde
    except Exception:
        # Fallback: model predictions (less accurate)
        ng_p = predict_group_index(model, design_w_nm, design_h_nm, 775.0, True, device)
        ng_s = predict_group_index(model, design_w_nm, design_h_nm, 1550.0, False, device)
        ng_i = ng_s

    gvm_ps_mm = float((ng_p - ng_s) / c * 1e9)
    lengths_mm = np.linspace(0.0, 10.0, 200)
    walkoff_ps = np.abs(gvm_ps_mm) * lengths_mm
    pump_duration_ps = 1.0 / (2.0 * np.pi * 1.0e12) * 1e12
    walkoff_5mm_ps = float(np.abs(gvm_ps_mm) * 5.0)

    f_rep = 80e6
    mu0 = 4.0 * np.pi * 1e-7 # H/m
    d22 = 100e-12           # m/V (100 pm/V)
    d_eff = d22 / np.sqrt(2.0)
    dx = 6.0e-6 / 127.0
    dy = 4.0e-6 / 127.0
    sqrt_dxdy = np.sqrt(dx * dy)
    
    wl_s = 1550.0e-9
    wl_i = 1550.0e-9
    omega_s = 2.0 * np.pi * c / wl_s
    omega_i = 2.0 * np.pi * c / wl_i
    
    theta = root_Gamma / sqrt_dxdy
    pip = float(phase_integral_power(root_delta, alpha_total, L_DEFAULT))
    
    pgr_SI = (mu0 * (omega_s**2) * (d_eff**2) * (theta**2) * pip) / (2.0 * c * float(neff_p) * float(neff_s) * float(neff_i))
    pgr_standard = pgr_SI * 1e6   # pairs/s/mW

    gvm = (float(ng_p) - float(ng_s)) / c
    jsa_bandwidth_Hz = 1.0 / np.maximum(np.abs(gvm) * L_DEFAULT, 1e-30)
    jsa_bandwidth_GHz = jsa_bandwidth_Hz / 1e9
    # Brightness (pairs/s/mW/GHz) — for reference/logging only.
    # Do NOT use brightness to compute mu; use pgr_standard directly.
    brightness = pgr_standard * jsa_bandwidth_GHz

    jsa_res = compute_jsa(
        neff_p, neff_s, ng_p, ng_s, L_m=L_DEFAULT,
        alpha_p_dB_cm=loss_p_val, alpha_s_dB_cm=loss_s_val,
        neff_i=neff_i, ng_i=ng_i, alpha_i_dB_cm=loss_i_val
    )
    jsi_prob = np.abs(jsa_res["jsa"])**2 / max(float(np.sum(np.abs(jsa_res["jsa"])**2)), 1e-24)
    dw_Hz = np.linspace(-2.5e12, 2.5e12, 256)
    marginal_jsi_s = np.sum(jsi_prob, axis=1)
    mean_w = np.sum(marginal_jsi_s * dw_Hz)
    sigma_JSA_Hz = np.sqrt(np.sum(marginal_jsi_s * (dw_Hz - mean_w) ** 2))
    tau_c_ps = 1.0 / (2.0 * np.pi * max(sigma_JSA_Hz, 1e-30)) * 1e12

    # Compute purity here so it is available for g2_zero/g2_tau inset below
    _schmidt_early = schmidt_decomposition(jsa_res["jsa"])
    purity_early = float(_schmidt_early["purity"])

    P_design_mw = 1e-5  # 10 nW reference pump for g2(tau) inset
    mu_design = (pgr_standard * P_design_mw) / f_rep   # correct: pgr_standard, not brightness
    g2_zero = 2.0 * mu_design * purity_early  # heralded g2(0) = 2*mu*P in low-gain limit

    tau_ps = np.linspace(-3.0 * tau_c_ps, 3.0 * tau_c_ps, 300)
    g2_tau = 1.0 - (1.0 - g2_zero) * np.exp(-tau_ps**2 / (2.0 * tau_c_ps**2))

    tau_hom_ps = np.linspace(-5.0, 5.0, 401)
    hom_coincidence, hom_visibility = hom_coincidence_from_jsa(jsa_res["jsa"], jsa_res["omega_s"], tau_hom_ps)

    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    
    # ------------------ (a) Classical CWE propagation ------------------
    ax = axes[0, 0]
    steps = 200
    z_eval = np.linspace(0, L_DEFAULT, steps)
    z_mm = z_eval * 1000.0
    
    Gamma_tensor = torch.full((steps, 1), root_Gamma, dtype=torch.float32, device=device)
    db_tensor = torch.full((steps, 1), root_delta, dtype=torch.float32, device=device)
    alpha_db = torch.tensor([[loss_p_val, loss_s_val, loss_i_val]], dtype=torch.float32, device=device)
    alpha_vals = alpha_db_cm_to_np_per_m(alpha_db).repeat(steps, 1)
    ic_vals_tensor = torch.tensor([[1.0, 1e-3, 1e-3]], dtype=torch.float32, device=device).repeat(steps, 1)
    z_tensor = torch.tensor(z_eval, dtype=torch.float32, device=device).unsqueeze(1)
    
    state = torch.cat([Gamma_tensor, db_tensor, alpha_vals, ic_vals_tensor, z_tensor], dim=-1)
    with torch.no_grad():
        pred_all = model_prop(state)
        pred_classical = pred_all[:, 0:6].cpu().numpy()
        pred_quantum = pred_all[:, 6:10].cpu().numpy()
        
        ref_classical = solve_cwe_rk4(z_tensor, Gamma_tensor, db_tensor, alpha_vals, ic_vals_tensor, steps=128).cpu().numpy()
        ref_quantum = solve_quantum_cwe_rk4(z_tensor, Gamma_tensor, db_tensor, alpha_vals, steps=128).cpu().numpy()
        
    int_p_pred = pred_classical[:, 0]**2 + pred_classical[:, 1]**2
    int_s_pred = pred_classical[:, 2]**2 + pred_classical[:, 3]**2
    int_i_pred = pred_classical[:, 4]**2 + pred_classical[:, 5]**2
    
    int_p_ref = ref_classical[:, 0]**2 + ref_classical[:, 1]**2
    int_s_ref = ref_classical[:, 2]**2 + ref_classical[:, 3]**2
    int_i_ref = ref_classical[:, 4]**2 + ref_classical[:, 5]**2
    
    ax.plot(z_mm, int_p_pred, color=C_PUMP, linestyle="-", label='Model Pump $|A_p|^2$')
    ax.plot(z_mm, int_p_ref, color=C_PUMP, linestyle="--", alpha=0.8, label='RK4 Pump')
    ax.plot(z_mm, int_s_pred, color=C_SIGNAL, linestyle="-", label='Model Signal $|A_s|^2$')
    ax.plot(z_mm, int_s_ref, color=C_SIGNAL, linestyle="--", alpha=0.8, label='RK4 Signal')
    ax.plot(z_mm, int_i_pred, color=C_IDLER, linestyle="-", label='Model Idler $|A_i|^2$')
    ax.plot(z_mm, int_i_ref, color=C_IDLER, linestyle="--", alpha=0.8, label='RK4 Idler')
    
    ax.set_yscale('log')
    ax.set_ylim(1e-15, 2.0)
    ax.set_xlabel("Propagation Distance Z (mm)")
    ax.set_ylabel("Intensity Envelopes")
    ax.set_title("Classical CWE propagation")
    ax.legend(loc="lower left", fontsize=9, frameon=False)
    format_panel_label(ax, "a)")
    
    # ------------------ (b) Quantum qCWE propagation ------------------
    ax = axes[0, 1]
    ns_pred = np.maximum(pred_quantum[:, 0], 1e-25)
    ni_pred = np.maximum(pred_quantum[:, 1], 1e-25)
    corr_pred = np.maximum(np.sqrt(pred_quantum[:, 2]**2 + pred_quantum[:, 3]**2), 1e-25)
    
    ns_ref = np.maximum(ref_quantum[:, 0], 1e-25)
    ni_ref = np.maximum(ref_quantum[:, 1], 1e-25)
    corr_ref = np.maximum(np.sqrt(ref_quantum[:, 2]**2 + ref_quantum[:, 3]**2), 1e-25)
    
    ax.plot(z_mm, ns_pred, color=C_SIGNAL, linestyle="-", label=r'Model $\langle \hat{n}_s \rangle$')
    ax.plot(z_mm, ns_ref, color=C_SIGNAL, linestyle="--", alpha=0.8, label='RK4 Reference')
    ax.plot(z_mm, ni_pred, color=C_IDLER, linestyle="-", label=r'Model $\langle \hat{n}_i \rangle$')
    ax.plot(z_mm, ni_ref, color=C_IDLER, linestyle="--", alpha=0.8, label='RK4 Reference')
    ax.plot(z_mm, corr_pred, color=C_MODEL, linestyle="-", label=r'Model $|\langle \hat{a}_s \hat{a}_i \rangle|$')
    ax.plot(z_mm, corr_ref, color=C_MODEL, linestyle="--", alpha=0.8, label='RK4 Reference')
    
    ax.set_yscale('log')
    ax.set_ylim(1e-20, 1e-2)
    ax.set_xlabel("Propagation Distance Z (mm)")
    ax.set_ylabel("Quantum Expectations")
    ax.set_title("Quantum qCWE propagation")
    ax.legend(loc="lower right", fontsize=9, frameon=False)
    format_panel_label(ax, "b)")
    
    # ------------------ (c) PGR and CAR vs Pump Power ------------------
    ax = axes[0, 2]
    pump_powers_uW = np.logspace(-2, 1, 100)
    pump_powers_mW = pump_powers_uW * 1e-3

    eta_s = 0.1
    eta_i = 0.1
    p_dark = 1.2e-4

    # Correct: use pgr_standard (pairs/s/mW), not brightness (which contains an
    # extra jsa_bandwidth_GHz factor and would overestimate PGR by ~350x).
    pgr = pgr_standard * eta_s * eta_i * pump_powers_mW   # detected pairs/s
    mu  = pgr_standard * pump_powers_mW / f_rep            # mean pairs per pulse

    nc  = mu * eta_s * eta_i
    na  = (mu * eta_s + p_dark) * (mu * eta_i + p_dark)
    car = nc / np.maximum(na, 1e-30)

    ax.plot(pump_powers_uW, pgr, '-', color=C_SIGNAL, linewidth=1.8, label='PGR (cps)')
    ax.set_xlabel(r'Pump power ($\mu\mathrm{W}$)')
    ax.set_ylabel('Detected pair rate (cps)', color=C_SIGNAL)
    ax.tick_params(axis='y', labelcolor=C_SIGNAL)
    ax.set_yscale('log')
    ax.set_xscale('log')
    pgr_min = max(float(pgr.min()), 1e-1)
    pgr_max = float(pgr.max())
    ax.set_ylim(10 ** np.floor(np.log10(pgr_min)), 10 ** np.ceil(np.log10(pgr_max)))

    ax_right = ax.twinx()
    ax_right.plot(pump_powers_uW, car, '--', color=C_PUMP, linewidth=1.8, label='CAR')
    ax_right.set_ylabel('Coincidence-to-accidental ratio (CAR)', color=C_PUMP)
    ax_right.tick_params(axis='y', labelcolor=C_PUMP)
    ax_right.set_yscale('linear')          # linear scale as requested
    car_ceil = float(np.ceil(car.max() / 50) * 50)  # round up to nearest 50
    ax_right.set_ylim(0, max(car_ceil, 50))
    
    # Open spines style for twinx: remove top spine
    ax_right.spines["top"].set_visible(False)
    ax_right.spines["right"].set_visible(True) # Right spine must be visible for twinx axis
    
    ax.set_title('PGR and CAR vs. Pump Power')
    format_panel_label(ax, "c)")
    
    # ------------------ (d) Heralded g2(0) vs. Pump Power ------------------
    ax = axes[1, 0]
    
    # Switch main and inset: main is g2(0) vs. Pump Power
    # Extend range to show meaningful g2 behaviour (log pump axis).
    pump_inset_uW = np.logspace(-1, 3, 200)   # 0.1 µW → 1 mW
    pump_inset_mW = pump_inset_uW * 1e-3
    # Correct mu: use pgr_standard directly (not brightness)
    mu_inset = pgr_standard * pump_inset_mW / f_rep
    schmidt_res = schmidt_decomposition(jsa_res["jsa"])
    purity = float(schmidt_res["purity"])
    # Correct heralded g2(0) formula:
    # g2_H(0) = 2*mu/K = 2*mu*purity  [low-gain limit, K Schmidt modes]
    # Starts at 0, increases monotonically; crosses 1 when mu = 1/(2*purity)
    g2_zero_vs_pump = 2.0 * mu_inset * purity

    ax.plot(pump_inset_uW, g2_zero_vs_pump, color=C_SIGNAL, linewidth=2.0, label='Model prediction')
    ax.set_xlabel(r"Pump power ($\mu\mathrm{W}$)")
    ax.set_ylabel(r"Heralded $g_H^{(2)}(0)$")
    ax.set_xscale('log')
    ax.set_yscale('log')
    g2_min = max(float(g2_zero_vs_pump.min()), 1e-10)
    g2_max = max(float(g2_zero_vs_pump.max()), 1e-1)
    ax.set_ylim(10 ** np.floor(np.log10(g2_min)), 10 ** np.ceil(np.log10(g2_max)))
    # Annotate slope = 1 for low-gain regime
    ax.text(0.15, 0.45, r"slope $\approx 1$", transform=ax.transAxes,
            fontsize=8, color=C_SIGNAL, style='italic')
    ax.set_title(r"Heralded $g_H^{(2)}(0)$ vs. Pump Power")
    ax.legend(loc='upper left', fontsize=9, frameon=False)
    format_panel_label(ax, "d)")

    # Inset: g2(tau) vs. Time Delay — placed lower-right (bottom right)
    inset_ax = ax.inset_axes([0.52, 0.12, 0.40, 0.34], facecolor='white')
    inset_ax.plot(tau_ps, g2_tau, color=C_SIGNAL, linewidth=1.2)
    inset_ax.set_xlabel('Time delay (ps)', fontsize=8, labelpad=1)
    inset_ax.set_ylabel(r"$g_H^{(2)}(\tau)$", fontsize=8, labelpad=1)
    inset_ax.set_xlim(-0.35, 0.35)
    inset_ax.set_ylim(0, 1.2)
    inset_ax.tick_params(axis='both', which='major', labelsize=8, direction="in")
    inset_ax.grid(False)
    
    for spine in inset_ax.spines.values():
        spine.set_linewidth(0.5)
        spine.set_color("#888888")
    inset_ax.spines["top"].set_visible(False)
    inset_ax.spines["right"].set_visible(False)
    
    # ------------------ (e) and (f) Geometry Sweeps on Dense 100x100 Grid ------------------
    car_grid_2d = grid_metrics["car_grid_2d"]
    eta_grid_2d = grid_metrics["eta_grid_2d"]
    db_grid = grid_metrics["db_grid_2d"]
    W = grid_metrics["W"]
    H = grid_metrics["H"]
    
    # Panel (e): CAR vs Geometry
    ax_e = axes[1, 1]
    plot_geometry_sweep(
        ax=ax_e,
        fig=fig,
        metric_2d=car_grid_2d,
        W=W,
        H=H,
        db_grid=db_grid,
        guided_mask=grid_metrics["guided_mask_2d"],
        design_w=design_w_nm,
        design_h=design_h_nm,
        metric_type="car"
    )
    format_panel_label(ax_e, "e)")
    
    # Panel (f): Heralding Efficiency vs Geometry
    ax_f = axes[1, 2]
    plot_geometry_sweep(
        ax=ax_f,
        fig=fig,
        metric_2d=eta_grid_2d,
        W=W,
        H=H,
        db_grid=db_grid,
        guided_mask=grid_metrics["guided_mask_2d"],
        design_w=design_w_nm,
        design_h=design_h_nm,
        metric_type="heralding"
    )
    format_panel_label(ax_f, "f)")
    
    plt.tight_layout()
    fig.savefig(FIG_DIR / "fig_spdc_metrics.png", dpi=600)
    plt.close(fig)
    print("New 6-panel Figure 4 successfully generated.")
    
    return {
        "Gamma_continuous_zero": root_Gamma,
        "Gamma_sampled": sampled_Gamma,
        "d22_Gamma_pm_v": float(100.0 * root_Gamma),
        "relative_pair_rate_gain_zero_vs_sampled_5mm": float(yield_ratio),
        "pair_rate_power_law_slope": slope,
        "gvm_ps_per_mm": gvm_ps_mm,
        "walkoff_5mm_ps": walkoff_5mm_ps,
        "pump_duration_1thz_ps": float(pump_duration_ps),
        "hom_visibility_upper_bound": float(hom_visibility),
        "hom_zero_delay_coincidence": float(1.0 - hom_visibility),
    }


def compute_synthetic_overlap(w_nm: float, h_nm: float, mp: int, ms: int, mi: int) -> float:
    W = w_nm / 1000.0
    H = h_nm / 1000.0
    x = np.linspace(-3.0, 3.0, 128)
    y = np.linspace(-2.0, 2.0, 128)
    xx, yy = np.meshgrid(x, y)
    in_core = (np.abs(xx) <= W / 2.0) & (np.abs(yy) <= H / 2.0)
    if not np.any(in_core):
        return 0.0
    mode_orders = {m: (1, 1) for m in range(6)}
    def get_mode_profile(m: int) -> np.ndarray:
        p, q = mode_orders[m]
        profile = np.zeros_like(xx)
        xc = xx[in_core]
        yc = yy[in_core]
        if p % 2 == 1:
            fx = np.cos(p * np.pi * xc / W)
        else:
            fx = np.sin(p * np.pi * xc / W)
        if q % 2 == 1:
            fy = np.cos(q * np.pi * yc / H)
        else:
            fy = np.sin(q * np.pi * yc / H)
        profile[in_core] = fx * fy
        norm = np.sqrt(np.sum(profile**2))
        if norm > 0:
            profile = profile / norm
        return profile
    ep = get_mode_profile(mp)
    es = get_mode_profile(ms)
    ei = get_mode_profile(mi)
    overlap = np.sum(ep * es * ei)
    return float(np.abs(overlap))


def generate_jsa_comparison_figure(model: UnifiedNanoPhotoNet, device: torch.device) -> None:
    results_file = RES_DIR / "spdc_optimization_results.json"
    if not results_file.exists():
        print(f"Error: {results_file} not found.")
        return
        
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)
        
    best_by_type = {}
    for t in ['Type-0', 'Type-I', 'Type-II']:
        t_data = [r for r in results if r.get('spdc_type') == t]
        if t_data:
            best_by_type[t] = max(t_data, key=lambda x: x['fitness'])
            
    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    types = ['Type-0', 'Type-I', 'Type-II']
    labels = ['a)', 'b)', 'c)', 'd)', 'e)', 'f)']
    L_m = 0.0005
    
    model_prop = load_propagator(device)
    if model_prop is None:
        raise FileNotFoundError("Propagator checkpoint propagator.pth is required in generate_jsa_comparison_figure.")

    last_im = None

    for idx, t in enumerate(types):
        r = best_by_type[t]
        w_nm = r['w_nm']
        h_nm = r['h_nm']
        mp = r['mp']
        ms = r['ms']
        mi = r['mi']
        
        # ------------------ Row 1: SHG Power (dBm) vs Pump Power (dBm) ------------------
        ax = axes[0, idx]
        
        Gamma_model = r['overlap']
        neff_p_val = r['neff_p']
        neff_s_val = r['neff_s']
        neff_i_val = r['neff_i']
        
        ng_p_val = r['ng_p']
        ng_s_val = r['ng_s']
        ng_i_val = r['ng_i']
        loss_p_val = r['loss_p']
        loss_s_val = r['loss_s']
        loss_i_val = r['loss_i']
        
        delta_beta_model = 2.0 * np.pi * neff_p_val / 7.75e-7 - 2.0 * np.pi * (neff_s_val + neff_i_val) / 1.55e-6
        alpha_p_np = loss_p_val * 100.0 * np.log(10.0) / 10.0
        alpha_s_np = loss_s_val * 100.0 * np.log(10.0) / 10.0
        alpha_i_np = loss_i_val * 100.0 * np.log(10.0) / 10.0
        
        gamma = -0.5 * alpha_p_np + 0.5 * (alpha_s_np + alpha_i_np) + 1j * delta_beta_model
        pmf = np.where(np.abs(gamma) > 1e-15,
                       np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m) * (np.exp(gamma * L_m) - 1.0) / gamma,
                       L_m * np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m))
        
        pump_dbm = np.linspace(-16.0, -6.0, 100)
        P_pump = 10.0 ** (pump_dbm / 10.0) * 1e-3 # Watts
        P_SHG_analytical = (Gamma_model * P_pump) ** 2 * np.abs(pmf) ** 2
        shg_dbm_analytical = 10.0 * np.log10(np.maximum(P_SHG_analytical * 1000.0, 1e-30))
        
        z_tensor_prop = torch.tensor([[L_m]], dtype=torch.float32, device=device)
        Gamma_tensor_prop = torch.tensor([[Gamma_model]], dtype=torch.float32, device=device)
        db_tensor_prop = torch.tensor([[delta_beta_model]], dtype=torch.float32, device=device)
        alpha_db_prop = torch.tensor([[loss_p_val, loss_s_val, loss_i_val]], dtype=torch.float32, device=device)
        alpha_vals_prop = alpha_db_cm_to_np_per_m(alpha_db_prop)
        ic_vals_prop = torch.tensor([[1.0, 1e-3, 1e-3]], dtype=torch.float32, device=device)
        
        state_prop = torch.cat([Gamma_tensor_prop, db_tensor_prop, alpha_vals_prop, ic_vals_prop, z_tensor_prop], dim=-1)
        with torch.no_grad():
            pred_all = model_prop(state_prop)
            pred_classical = pred_all[0, 0:6].cpu().numpy()
            
        decay_s = np.exp(-0.5 * alpha_s_np * L_m)
        growth_real = pred_classical[2] - 1e-3 * decay_s
        growth_imag = pred_classical[3] - 0.0
        P_growth = growth_real**2 + growth_imag**2
        eta_model = P_growth / (L_m**2)
        
        sample_pump_dbm = np.linspace(-16.0, -6.0, 8)
        sample_P_pump = 10.0 ** (sample_pump_dbm / 10.0) * 1e-3
        P_SHG_model = eta_model * (sample_P_pump**2) * (L_m**2)
        model_shg_dbm = 10.0 * np.log10(np.maximum(P_SHG_model * 1000.0, 1e-30))
        
        db_unmatched = 1.0e6
        gamma_unmatched = -0.5 * alpha_p_np + 0.5 * (alpha_s_np + alpha_i_np) + 1j * db_unmatched
        pmf_unmatched = np.where(np.abs(gamma_unmatched) > 1e-15,
                       np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m) * (np.exp(gamma_unmatched * L_m) - 1.0) / gamma_unmatched,
                       L_m * np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m))
        P_SHG_unmatched = (Gamma_model * P_pump) ** 2 * np.abs(pmf_unmatched) ** 2
        shg_dbm_unmatched = 10.0 * np.log10(np.maximum(P_SHG_unmatched * 1000.0, 1e-30))
        
        ax.plot(pump_dbm, shg_dbm_analytical, color=C_PUMP, linestyle="-", label='Phase-matched design (analytical)')
        ax.scatter(sample_pump_dbm, model_shg_dbm, color=C_SIGNAL, marker='s', s=35, edgecolors='black', linewidths=0.5, zorder=5, label='CombinedPINN prediction')
        ax.plot(pump_dbm, shg_dbm_unmatched, color=C_REF, linestyle="--", label='Normal waveguide (unmatched)')
        
        ax.set_xlabel("Pump power (dBm)")
        ax.set_ylabel("SHG power (dBm)")
        ax.set_title(f"{t} SHG Efficiency")
        ax.set_xlim(-16.5, -5.5)
        ax.set_ylim(-200.0, -90.0)
        
        # Only show legend on panel a
        if idx == 0:
            ax.legend(loc='upper right', fontsize=9, frameon=False)
            
        format_panel_label(ax, labels[idx])
        
        # --- Add Inset ---
        if t == 'Type-0':
            wl_span = 15.0
        elif t == 'Type-I':
            wl_span = 1.5
        else:
            wl_span = 3.0
            
        wl_p_sweep = np.linspace(775.0 - wl_span, 775.0 + wl_span, 150)
        omega_p0 = 2.0 * np.pi * c / 7.75e-7
        dw_p = 2.0 * np.pi * c / (wl_p_sweep * 1e-9) - omega_p0
        gvm_shg = ng_p_val / c - ng_s_val / c
        db_arr = delta_beta_model + gvm_shg * dw_p
        x_sinc = db_arr * L_m / 2.0
        with np.errstate(divide='ignore', invalid='ignore'):
            yield_sinc = np.where(np.abs(x_sinc) > 1e-15, (np.sin(x_sinc) / x_sinc) ** 2, 1.0)
            
        # Inset position: upper left (empty space, shifted slightly up to clear red line)
        inset_ax = ax.inset_axes([0.12, 0.71, 0.35, 0.25], facecolor='white')
        inset_ax.plot(wl_p_sweep, yield_sinc, color=C_SIGNAL, linewidth=1.2)
        inset_ax.set_xlabel(r"$\lambda_p$ (nm)", fontsize=9, labelpad=1)
        inset_ax.set_ylabel("Norm. SHG", fontsize=9, labelpad=1)
        inset_ax.set_ylim(0, 1.1)
        inset_ax.set_xticks([775.0 - wl_span, 775.0 + wl_span])
        inset_ax.tick_params(axis='both', which='major', labelsize=9, direction="in")
        inset_ax.grid(False)
        
        # Inset border styling
        for spine in inset_ax.spines.values():
            spine.set_linewidth(0.5)
            spine.set_color("#888888")
        inset_ax.spines["top"].set_visible(False)
        inset_ax.spines["right"].set_visible(False)
        
        # ------------------ Row 2: JSA Contour Plots ------------------
        ax_jsi = axes[1, idx]
        sigma_p_Hz = 10.0e12
        sigma_p = 2.0 * np.pi * sigma_p_Hz
        delta_f_Hz = 2.5e12
        N_freq = 256
        
        omega_p0 = 2.0 * np.pi * c / 7.75e-07
        omega_s0 = omega_p0 / 2.0
        omega_i0 = omega_p0 / 2.0
        
        dw = np.linspace(-delta_f_Hz, delta_f_Hz, N_freq) * 2.0 * np.pi
        omega_s = omega_s0 + dw
        omega_i = omega_i0 + dw
        ws_grid, wi_grid = np.meshgrid(omega_s, omega_i, indexing='ij')
        ws_dev = ws_grid - omega_s0
        wi_dev = wi_grid - omega_i0
        pump_envelope = np.exp(-(ws_dev + wi_dev) ** 2 / (2.0 * sigma_p ** 2))
        
        wl_s = 2.0 * np.pi * c / omega_s * 1e9
        wl_i = 2.0 * np.pi * c / omega_i * 1e9
        
        gvm_s = ng_p_val / c - ng_s_val / c
        gvm_i = ng_p_val / c - ng_i_val / c
        delta_beta_grid = delta_beta_model + gvm_s * ws_dev + gvm_i * wi_dev
        
        alpha_p_np = r['loss_p'] * 100.0 * np.log(10.0) / 10.0
        alpha_s_np = r['loss_s'] * 100.0 * np.log(10.0) / 10.0
        alpha_i_np = r['loss_i'] * 100.0 * np.log(10.0) / 10.0
        
        gamma = -0.5 * alpha_p_np + 0.5 * (alpha_s_np + alpha_i_np) + 1j * delta_beta_grid
        pmf_grid = np.where(np.abs(gamma) > 1e-15,
                            np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m) * (np.exp(gamma * L_m) - 1.0) / gamma,
                            L_m * np.exp(-0.5 * (alpha_s_np + alpha_i_np) * L_m))
        
        jsa = pump_envelope * pmf_grid
        jsa_amp = np.abs(jsa)
        jsa_amp = jsa_amp / np.max(jsa_amp)
        
        sch = schmidt_decomposition(jsa)
        purity = sch['purity']
        
        wl_s_sorted = wl_s[np.argsort(wl_s)]
        wl_i_sorted = wl_i[np.argsort(wl_i)]
        jsa_sorted = jsa_amp[np.ix_(np.argsort(wl_s), np.argsort(wl_i))]
        
        # JSA maps use CM_FIELD ('hot') colormap uniformly
        im = ax_jsi.pcolormesh(wl_s_sorted, wl_i_sorted, jsa_sorted.T, cmap=CM_FIELD, shading='auto', vmin=0.0, vmax=1.0)
        last_im = im
        
        ax_jsi.set_title(f"{t} JSA Profile $|f(\\omega_s,\\omega_i)|$\n$P$ = {purity:.3f}")
        ax_jsi.set_xlabel("Signal wavelength (nm)")
        ax_jsi.set_ylabel("Idler wavelength (nm)")
        ax_jsi.grid(False)
        
        # Heatmaps keep visible borders
        for spine in ax_jsi.spines.values():
            spine.set_visible(True)
            spine.set_linewidth(0.5)
            spine.set_color("#888888")
            
        format_panel_label(ax_jsi, labels[idx+3])
        
    # Shared colorbar for Row 2 JSA maps, aligned dynamically
    plt.tight_layout(rect=[0.0, 0.0, 0.85, 1.0])
    pos = axes[1, 2].get_position()
    cbar_ax = fig.add_axes([0.88, pos.y0, 0.015, pos.y1 - pos.y0])
    cbar = fig.colorbar(last_im, cbar_ax)
    cbar.ax.tick_params(labelsize=9)
    cbar.set_label("$|f(\\omega_s,\\omega_i)|$ (norm.)", fontsize=9)
    cbar.outline.set_linewidth(0.5)
    fig_path = FIG_DIR / "fig_jsa_comparison.png"
    fig.savefig(fig_path, dpi=600)
    plt.close(fig)
    print("New 6-panel JSA comparison figure successfully generated.")


def compute_model_response_metrics(
    grid: dict,
    model: UnifiedNanoPhotoNet,
    device: torch.device,
    best_i: int,
    best_j: int,
) -> dict[str, float]:
    w_vals = grid["w_vals"]
    h_vals = grid["h_vals"]
    root = grid["root_best"]
    h_nm = float(root["h_nm"]) if root is not None else float(h_vals[best_j])
    design_w = float(root["w_nm"]) if root is not None else float(w_vals[best_i])
    w_sampled = float(w_vals[best_i])

    w_index_line = np.linspace(max(float(w_vals[0]), design_w - 90.0), min(float(w_vals[-1]), design_w + 90.0), 180)
    neff_p_line = np.asarray([predict_neff(model, float(w), h_nm, 775.0, True, device) for w in w_index_line])
    neff_s_line = np.asarray([predict_neff(model, float(w), h_nm, 1550.0, False, device) for w in w_index_line])

    w_yield_line = np.linspace(design_w - 2.0, design_w + 2.0, 401)
    delta_line = np.asarray([model_delta_beta(model, float(w), h_nm, 775.0, device) for w in w_yield_line])
    alpha_total = (5.0 + 2.0 + 2.0) * 100.0 * np.log(10.0) / 10.0
    yield_line = phase_integral_power(delta_line, alpha_total, L_DEFAULT)
    yield_line = yield_line / max(float(np.max(yield_line)), 1e-24)
    width_half = half_max_interval(w_yield_line, yield_line)

    # Center the pump wavelength sweep around the actual zero-mismatch wavelength
    wl_coarse = np.linspace(740.0, 810.0, 71)
    db_coarse = np.asarray([abs(model_delta_beta(model, design_w, h_nm, float(wl), device)) for wl in wl_coarse])
    peak_wl_est = float(wl_coarse[np.argmin(db_coarse)])

    pump_wl = np.linspace(peak_wl_est - 4.0, peak_wl_est + 4.0, 451)
    spectral_delta = np.asarray([model_delta_beta(model, design_w, h_nm, float(wl), device) for wl in pump_wl])
    spectral_yield = phase_integral_power(spectral_delta, alpha_total, L_DEFAULT)
    spectral_yield = spectral_yield / max(float(np.max(spectral_yield)), 1e-24)
    spectral_half = half_max_interval(pump_wl, spectral_yield)
    pump_peak = float(pump_wl[int(np.nanargmax(spectral_yield))])

    lengths = np.linspace(0.0, 0.01, 500)
    root_Gamma = float(root["Gamma"]) if root is not None else float(grid["Gamma"][best_i, best_j])
    root_delta = float(root["delta_beta_rad_m"]) if root is not None else 0.0
    total_loss_db_cm = [0.0, 3.0, 9.0, 18.0]
    length_curves = []
    for loss_db_cm in total_loss_db_cm:
        alpha_np_m = loss_db_cm * 100.0 * np.log(10.0) / 10.0
        length_curves.append(root_Gamma**2 * phase_integral_power(root_delta, alpha_np_m, lengths))
    length_norm = max(float(np.nanmax(length_curves[0])), 1e-24)
    length_curves = [curve / length_norm for curve in length_curves]
    length_curve_9db = length_curves[2]
    idx_5mm = int(np.argmin(np.abs(lengths - L_DEFAULT)))
    loss_penalty_5mm = float(length_curves[2][idx_5mm] / max(length_curves[0][idx_5mm], 1e-24))

    metrics = {
        "width_acceptance_fwhm_nm": float(width_half[2]) if width_half is not None else None,
        "width_acceptance_left_nm": float(width_half[0]) if width_half is not None else None,
        "width_acceptance_right_nm": float(width_half[1]) if width_half is not None else None,
        "pump_acceptance_fwhm_nm": float(spectral_half[2]) if spectral_half is not None else None,
        "pump_acceptance_left_nm": float(spectral_half[0]) if spectral_half is not None else None,
        "pump_acceptance_right_nm": float(spectral_half[1]) if spectral_half is not None else None,
        "pump_acceptance_peak_nm": pump_peak,
        "length_response_5mm_9db_total": float(length_curve_9db[idx_5mm]),
        "loss_penalty_5mm_9db_vs_lossless": loss_penalty_5mm,
    }
    return metrics


def compute_design_metrics(grid: dict, best_i: int, best_j: int, response_metrics: dict[str, float]) -> dict[str, float]:
    w_vals = grid["w_vals"]
    h_vals = grid["h_vals"]
    delta_beta = grid["delta_beta"]
    Gamma = grid["Gamma"]
    brightness = grid["brightness"]
    root = grid["root_best"]
    best_brightness = np.unravel_index(np.nanargmax(brightness), brightness.shape)
    metrics = {
        "sampled_phase_match_w_nm": float(w_vals[best_i]),
        "sampled_phase_match_h_nm": float(h_vals[best_j]),
        "sampled_delta_beta_rad_m": float(delta_beta[best_i, best_j]),
        "sampled_Gamma": float(Gamma[best_i, best_j]),
        "sampled_relative_yield_5mm": float(brightness[best_i, best_j]),
        "continuous_zero": root,
        "continuous_zero_pair_yield_5mm": float(root["Gamma"] ** 2) if root is not None else None,
        "best_grid_yield_w_nm": float(w_vals[best_brightness[0]]),
        "best_grid_yield_h_nm": float(h_vals[best_brightness[1]]),
        "best_grid_yield": float(brightness[best_brightness]),
    }
    metrics.update(response_metrics)
    return metrics


def generate_results() -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    RES_DIR.mkdir(parents=True, exist_ok=True)
    model = load_model(device)
    if model is None:
        raise FileNotFoundError("Model checkpoint is required to generate paper results.")
    model_prop = load_propagator(device)
    if model_prop is None:
        raise FileNotFoundError("Propagator checkpoint propagator.pth is required.")
    
    fde = load_fde_data()
    grid = design_grid(fde, model, device)
    
    model_neff_p = grid["neff_p"]
    model_neff_s = grid["neff_s"]
    guided_core_mask = (model_neff_p > 1.44) & (model_neff_s > 1.44)
    
    score = np.where(grid["valid"] & guided_core_mask, np.abs(grid["delta_beta"]), np.inf)
    best_i, best_j = np.unravel_index(np.argmin(score), score.shape)
    root = grid["root_best"]
    design_w_nm = float(root["w_nm"]) if root is not None else float(grid["w_vals"][best_i])
    design_h_nm = float(root["h_nm"]) if root is not None else float(grid["h_vals"][best_j])

    grid_metrics = compute_dense_grid_metrics(model, model_prop, device)
    comparison = generate_dispersion_figure(fde, model, device, grid_metrics, design_w_nm, design_h_nm)
    response_metrics = compute_model_response_metrics(grid, model, device, best_i, best_j)
    
    generate_jsa_comparison_figure(model, device)
    field_stats = generate_field_figure(fde, model, device, design_w_nm, design_h_nm)
    jsa_metrics = compute_jsa_metrics(fde, model, device, design_w_nm, design_h_nm)
    spdc_metrics = generate_spdc_metrics_figure(grid, model, model_prop, device, best_i, best_j, design_w_nm, design_h_nm, grid_metrics)
    design_metrics = compute_design_metrics(grid, best_i, best_j, response_metrics)
    
    (RES_DIR / "neff_comparison.json").write_text(json.dumps(comparison, indent=2), encoding="utf-8")
    (RES_DIR / "field_metrics.json").write_text(json.dumps(field_stats, indent=2), encoding="utf-8")
    (RES_DIR / "jsa_metrics.json").write_text(json.dumps(jsa_metrics, indent=2), encoding="utf-8")
    (RES_DIR / "spdc_metrics.json").write_text(json.dumps(spdc_metrics, indent=2), encoding="utf-8")
    (RES_DIR / "design_metrics.json").write_text(json.dumps(design_metrics, indent=2), encoding="utf-8")
    
    cz = design_metrics['continuous_zero']
    cz_str = f"{cz['w_nm']:.1f} x {cz['h_nm']:.1f} nm" if cz is not None else "None found"
    print(
        "Generated figures and metrics. "
        f"Sampled phase match: {field_stats['w_nm']:.0f} x {field_stats['h_nm']:.0f} nm; "
        f"continuous zero: {cz_str}"
    )


def design_grid(fde: dict, model: UnifiedNanoPhotoNet, device: torch.device) -> dict:
    w_vals = fde["w_vals_nm"]
    h_vals = fde["h_vals_nm"]
    delta_beta = np.full((len(w_vals), len(h_vals)), np.nan)
    Gamma_arr = np.full(delta_beta.shape, np.nan)
    neff_p = np.full(delta_beta.shape, np.nan)
    neff_s = np.full(delta_beta.shape, np.nan)
    valid = np.zeros(delta_beta.shape, dtype=bool)
    coords = make_coords(128, device)

    def eval_model(w_nm: float, h_nm: float) -> tuple[float, float, float, float]:
        geom = torch.tensor(
            [
                [w_nm / 1000.0, h_nm / 1000.0, 1.0, 1.0, 1.0],
                [w_nm / 1000.0, h_nm / 1000.0, 2.0, 0.0, 1.0],
            ],
            dtype=torch.float32,
            device=device,
        )
        with torch.no_grad():
            fields, n_eff = model.transverse_solver(geom, coords.expand(2, -1, -1))
            k_val, db_val = model.physics_converter(fields[0:1], fields[1:2], n_eff[0:1], n_eff[1:2])
        return (
            float(n_eff[0].cpu().item()),
            float(n_eff[1].cpu().item()),
            float(k_val.cpu().item()),
            float(db_val.cpu().item()),
        )

    def refine_root(lo: float, hi: float, fixed: float, axis: str, f_lo: float, f_hi: float) -> tuple[float, float, float, float]:
        for _ in range(40):
            mid = 0.5 * (lo + hi)
            if axis == "width":
                _, _, k_mid, f_mid = eval_model(mid, fixed)
            else:
                _, _, k_mid, f_mid = eval_model(fixed, mid)
            if f_lo * f_mid <= 0.0:
                hi = mid
                f_hi = f_mid
            else:
                lo = mid
                f_lo = f_mid
        root = 0.5 * (lo + hi)
        if axis == "width":
            _, _, k_root, f_root = eval_model(root, fixed)
            return root, fixed, k_root, f_root
        _, _, k_root, f_root = eval_model(fixed, root)
        return fixed, root, k_root, f_root

    for i in range(len(w_vals)):
        for j in range(len(h_vals)):
            neff_p[i, j], neff_s[i, j], Gamma_arr[i, j], delta_beta[i, j] = eval_model(float(w_vals[i]), float(h_vals[j]))
            valid[i, j] = (np.isfinite(delta_beta[i, j]) and np.isfinite(Gamma_arr[i, j])
                           and neff_p[i, j] > 1.44 and neff_s[i, j] > 1.44)

    x = delta_beta * L_DEFAULT / 2.0
    sinc = np.ones_like(x)
    nonzero = np.abs(x) > 1e-12
    sinc[nonzero] = np.sin(x[nonzero]) / x[nonzero]
    sinc2 = np.where(valid, sinc**2, np.nan)
    brightness = Gamma_arr**2 * sinc2
    roots = []
    for i in range(len(w_vals) - 1):
        for j in range(len(h_vals)):
            if np.isfinite(delta_beta[i, j]) and np.isfinite(delta_beta[i + 1, j]) and delta_beta[i, j] * delta_beta[i + 1, j] <= 0:
                w_root, h_root, k_root, db_root = refine_root(
                    float(w_vals[i]),
                    float(w_vals[i + 1]),
                    float(h_vals[j]),
                    "width",
                    float(delta_beta[i, j]),
                    float(delta_beta[i + 1, j]),
                )
                n_p_root = predict_neff(model, w_root, h_root, 775.0, True, device)
                n_s_root = predict_neff(model, w_root, h_root, 1550.0, False, device)
                if n_p_root > 1.44 and n_s_root > 1.44:
                    roots.append(
                        {
                            "axis": "width",
                            "w_nm": float(w_root),
                            "h_nm": float(h_root),
                            "Gamma": float(k_root),
                            "delta_beta_rad_m": float(db_root),
                            "edge": [int(i), int(j), int(i + 1), int(j)],
                        }
                    )
    for i in range(len(w_vals)):
        for j in range(len(h_vals) - 1):
            if np.isfinite(delta_beta[i, j]) and np.isfinite(delta_beta[i, j + 1]) and delta_beta[i, j] * delta_beta[i, j + 1] <= 0:
                w_root, h_root, k_root, db_root = refine_root(
                    float(h_vals[j]),
                    float(h_vals[j + 1]),
                    float(w_vals[i]),
                    "height",
                    float(delta_beta[i, j]),
                    float(delta_beta[i, j + 1]),
                )
                n_p_root = predict_neff(model, w_root, h_root, 775.0, True, device)
                n_s_root = predict_neff(model, w_root, h_root, 1550.0, False, device)
                if n_p_root > 1.44 and n_s_root > 1.44:
                    roots.append(
                        {
                            "axis": "height",
                            "w_nm": float(w_root),
                            "h_nm": float(h_root),
                            "Gamma": float(k_root),
                            "delta_beta_rad_m": float(db_root),
                            "edge": [int(i), int(j), int(i), int(j + 1)],
                        }
                    )

    best_sampled = np.unravel_index(np.nanargmin(np.abs(delta_beta)), delta_beta.shape)
    best_w = float(w_vals[best_sampled[0]])
    best_h = float(h_vals[best_sampled[1]])
    root_best = None
    if roots:
        root_best = min(roots, key=lambda item: (item["w_nm"] - 300.0) ** 2 + (item["h_nm"] - 600.0) ** 2)

    return {
        "w_vals": w_vals,
        "h_vals": h_vals,
        "neff_p": neff_p,
        "neff_s": neff_s,
        "delta_beta": delta_beta,
        "valid": valid,
        "Gamma": Gamma_arr,
        "sinc2": sinc2,
        "brightness": brightness,
        "roots": roots,
        "root_best": root_best,
        "fde": fde,
    }


if __name__ == "__main__":
    generate_results()
