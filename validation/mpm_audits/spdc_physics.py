from __future__ import annotations
import math
from pathlib import Path
from typing import Any
import h5py
import numpy as np
import scipy.io
from src.constants import C0
from src.data_layout import canonical_profile_relpath

def cm_per_gw_to_m_per_w(value_cm_per_gw: float) -> float:
    return float(value_cm_per_gw) * 1e-11

def rk4_propagate_gnlse(length_m: float, num_steps: int, pump_amplitude_w_sqrt: complex, alpha_p_per_m: float=0.0, beta_tpa_m_per_w: float=0.0, aeff_p_m2: float=1e-12, gamma_nl: float=0.0) -> dict[str, np.ndarray]:
    dz = length_m / max(1, num_steps)
    A = complex(pump_amplitude_w_sqrt)
    z_arr = np.linspace(0.0, length_m, num_steps + 1)
    P_arr = np.empty(num_steps + 1)
    P_arr[0] = abs(A) ** 2

    def _rhs(a: complex) -> complex:
        p = abs(a) ** 2
        loss = -0.5 * alpha_p_per_m * a
        tpa = -0.5 * beta_tpa_m_per_w * p / aeff_p_m2 * a
        kerr = 1j * gamma_nl * p * a
        return loss + tpa + kerr
    for i in range(num_steps):
        k1 = _rhs(A)
        k2 = _rhs(A + 0.5 * dz * k1)
        k3 = _rhs(A + 0.5 * dz * k2)
        k4 = _rhs(A + dz * k3)
        A = A + dz / 6.0 * (k1 + 2 * k2 + 2 * k3 + k4)
        P_arr[i + 1] = max(0.0, abs(A) ** 2)
    return {'z_m': z_arr, 'P_p_W': P_arr}

def _load_mat(path: Path) -> dict:
    try:
        return scipy.io.loadmat(str(path), squeeze_me=True)
    except NotImplementedError:
        out: dict = {}
        with h5py.File(str(path), 'r') as fh:

            def _visitor(name: str, node: h5py.Dataset) -> None:
                if isinstance(node, h5py.Dataset):
                    out[name.replace('/', '.')] = np.array(node)
            fh.visititems(_visitor)
        return out

def _get(mat: dict, *keys: str) -> np.ndarray:
    for k in keys:
        if k in mat:
            return np.asarray(mat[k])
    raise KeyError(f'None of {keys!r} found. Available: {list(mat)[:8]}')

def load_neff_table(data_dir: Path, wl_nm: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    mat = _load_mat(data_dir / f'neff_{wl_nm}.mat')
    widths_m = _get(mat, 'neff_data.widths', 'widths').reshape(-1)
    heights_m = _get(mat, 'neff_data.heights', 'heights').reshape(-1)
    raw = _get(mat, 'neff_data.neff', 'neff')
    if raw.dtype.names and 'real' in raw.dtype.names:
        raw = raw['real'] + 1j * raw['imag']
    else:
        raw = raw.astype(complex)
    if raw.ndim == 3:
        raw = raw.transpose(2, 1, 0)
    elif raw.ndim == 2:
        raw = raw.T[:, :, np.newaxis]
    return (widths_m, heights_m, raw)

def _neff_at(widths_m: np.ndarray, heights_m: np.ndarray, neff_cube: np.ndarray, w_m: float, h_m: float, mode_idx: int) -> np.ndarray:
    mi = min(mode_idx, neff_cube.shape[2] - 1)
    iw = np.argmin(np.abs(widths_m - w_m))
    ih = np.argmin(np.abs(heights_m - h_m))
    return np.real(neff_cube[iw, ih, mi])

def fit_dispersion_coefficients(widths_m: np.ndarray, heights_m: np.ndarray, neff_pump_cube: np.ndarray, neff_signal_cube: np.ndarray, *, best_width_m: float, best_height_m: float, pump_mode_idx: int=0, signal_mode_idx: int=0, wl_pump_nm: int=775, signal_start_nm: float=1400.0, signal_end_nm: float=1700.0, n_dispersion: int=5) -> dict[str, Any]:
    from simulation.waveguide_config import refractive_index
    wl_pump_m = wl_pump_nm * 1e-09
    neff_p_nom = _neff_at(widths_m, heights_m, neff_pump_cube, best_width_m, best_height_m, pump_mode_idx)
    neff_nom = _neff_at(widths_m, heights_m, neff_signal_cube, best_width_m, best_height_m, signal_mode_idx)
    wl_s_arr = np.linspace(signal_start_nm * 1e-09, signal_end_nm * 1e-09, max(n_dispersion * 10, 50))
    omega_s_arr = 2.0 * np.pi * C0 / wl_s_arr
    omega_s0 = np.pi * C0 / wl_pump_m
    n_bulk_s_nom = refractive_index(signal_start_nm * 0.001 + (signal_end_nm - signal_start_nm) * 0.0005)
    n_bulk_s_nom = refractive_index(1.55)
    wl_p_arr = np.linspace(wl_pump_m * 0.9, wl_pump_m * 1.1, max(n_dispersion * 10, 50))
    omega_p_arr = 2.0 * np.pi * C0 / wl_p_arr
    omega_p0 = 2.0 * omega_s0
    n_bulk_p_nom = refractive_index(wl_pump_nm * 0.001)
    n_bulk_s_arr = np.array([refractive_index(wl * 1000000.0) for wl in wl_s_arr])
    neff_s_arr = neff_nom + (n_bulk_s_arr - n_bulk_s_nom)
    beta_s_arr = neff_s_arr * omega_s_arr / C0
    omega_rel_s = omega_s_arr - omega_s0
    poly_s = np.polyfit(omega_rel_s, beta_s_arr, min(n_dispersion, len(omega_rel_s) - 1))
    coeff_S = poly_s[::-1].tolist()
    n_bulk_p_arr = np.array([refractive_index(wl * 1000000.0) for wl in wl_p_arr])
    neff_p_arr = neff_p_nom + (n_bulk_p_arr - n_bulk_p_nom)
    beta_p_arr = neff_p_arr * omega_p_arr / C0
    omega_rel_p = omega_p_arr - omega_p0
    poly_p = np.polyfit(omega_rel_p, beta_p_arr, min(n_dispersion, len(omega_rel_p) - 1))
    coeff_F = poly_p[::-1].tolist()
    beta1_s = coeff_S[1] if len(coeff_S) > 1 else neff_nom / C0
    beta1_p = coeff_F[1] if len(coeff_F) > 1 else neff_p_nom / C0
    gvm = abs(beta1_s - beta1_p)
    beta2_s = coeff_S[2] * 2.0 if len(coeff_S) > 2 else 0.0
    beta2_p = coeff_F[2] * 2.0 if len(coeff_F) > 2 else 0.0
    return {'coeff_F': coeff_F, 'coeff_S': coeff_S, 'omega_s_center': float(omega_s0), 'omega_p_center': float(omega_p0), 'neff_pump': float(neff_p_nom), 'neff_signal': float(neff_nom), 'gvm_s_per_m': float(gvm), 'beta2_signal': float(beta2_s), 'beta2_pump': float(beta2_p), 'wl_pump_nm': wl_pump_nm, 'signal_start_nm': signal_start_nm, 'signal_end_nm': signal_end_nm}

def compute_effective_mode_overlap(data_dir: Path, width_nm: int, height_nm: int, wl_pump_nm: int=775, wl_signal_nm: int=1550, pump_mode_idx: int=1, signal_mode_idx: int=1) -> dict[str, float]:
    relpath_p = canonical_profile_relpath(width_nm, height_nm, wl_pump_nm, pump_mode_idx)
    relpath_s = canonical_profile_relpath(width_nm, height_nm, wl_signal_nm, signal_mode_idx)
    path_p = data_dir / relpath_p
    path_s = data_dir / relpath_s
    if not path_p.exists() or not path_s.exists():
        return {'gamma_overlap': 0.5, 'Aeff_pump': float('nan'), 'Aeff_signal': float('nan'), 'Aeff_eff': float('nan'), 'source': 'estimated'}
    mat_p = _load_mat(path_p)
    mat_s = _load_mat(path_s)

    def _pget(mat: dict, key: str) -> np.ndarray:
        for k in (key, f'profile_data.{key}'):
            if k in mat:
                return np.asarray(mat[k])
        raise KeyError(f'{key!r} not found in {list(mat)[:6]}')
    Ep_raw = _pget(mat_p, 'Ey').astype(complex)
    Es_raw = _pget(mat_s, 'Ey').astype(complex)
    y_p = _pget(mat_p, 'y').reshape(-1)
    z_p = _pget(mat_p, 'z').reshape(-1)
    dy = float(abs(y_p[1] - y_p[0])) if len(y_p) > 1 else 1.0
    dz = float(abs(z_p[1] - z_p[0])) if len(z_p) > 1 else 1.0
    if Ep_raw.shape != Es_raw.shape:
        from scipy.interpolate import RegularGridInterpolator as RGI
        y_s = _pget(mat_s, 'y').reshape(-1)
        z_s = _pget(mat_s, 'z').reshape(-1)
        interp = RGI((z_s, y_s), Es_raw, bounds_error=False, fill_value=0j)
        ZZ, YY = np.meshgrid(z_p, y_p, indexing='ij')
        Es_raw = interp(np.stack([ZZ.ravel(), YY.ravel()], axis=1)).reshape(Ep_raw.shape)
    Ep = Ep_raw
    Es = Es_raw
    norm_p = np.sum(np.abs(Ep) ** 2) * dy * dz
    norm_s = np.sum(np.abs(Es) ** 2) * dy * dz
    if norm_p <= 0 or norm_s <= 0:
        return {'gamma_overlap': 0.0, 'Aeff_pump': float('nan'), 'Aeff_signal': float('nan'), 'Aeff_eff': float('nan'), 'source': 'zero-field'}
    
    # Load effective refractive indices from profiles, with realistic NbOCl2 defaults
    n_p = float(np.real(np.asarray(mat_p.get('neff', mat_p.get('profile_data.neff', 2.4927))).reshape(-1)[0]))
    n_s = float(np.real(np.asarray(mat_s.get('neff', mat_s.get('profile_data.neff', 2.3941))).reshape(-1)[0]))
    
    overlap_num = np.sum(np.conj(Ep) * Es * Es) * dy * dz
    
    # Poynting-vector based power normalization factor:
    # N_j = (n_j / (2 * Z0)) * \iint |E_t|^2 dy dz
    # gamma = |overlap_num|^2 / (N_p * N_s^2)
    # Since we integrate only transverse component Ey, we approximate E_t \approx Ey.
    Z0 = 376.730313
    gamma = ((2.0 * Z0) ** 3 / (n_p * n_s ** 2)) * (np.abs(overlap_num) ** 2 / (norm_p * norm_s ** 2))
    
    Aeff_p = norm_p ** 2 / (np.sum(np.abs(Ep) ** 4) * dy * dz) if np.sum(np.abs(Ep) ** 4) > 0 else float('nan')
    Aeff_s = norm_s ** 2 / (np.sum(np.abs(Es) ** 4) * dy * dz) if np.sum(np.abs(Es) ** 4) > 0 else float('nan')
    return {'gamma_overlap': gamma, 'Aeff_pump': float(Aeff_p), 'Aeff_signal': float(Aeff_s), 'Aeff_eff': float(math.sqrt(Aeff_p * Aeff_s)) if not math.isnan(Aeff_p) and (not math.isnan(Aeff_s)) and (Aeff_p > 0) and (Aeff_s > 0) else float('nan'), 'source': 'profile_integral'}


def _phase_matching_function(omega_s: np.ndarray, omega_i: np.ndarray, *, coeff_F: list[float], coeff_S: list[float], interaction_length_m: float, omega_s_center: float, omega_p_center: float) -> np.ndarray:
    coeff_S_arr = np.array(coeff_S)
    coeff_F_arr = np.array(coeff_F)

    def beta_s(w: np.ndarray) -> np.ndarray:
        rel = w - omega_s_center
        return sum((coeff_S_arr[k] * rel ** k for k in range(len(coeff_S_arr))))

    def beta_p(w: np.ndarray) -> np.ndarray:
        rel = w - omega_p_center
        return sum((coeff_F_arr[k] * rel ** k for k in range(len(coeff_F_arr))))
    OS, OI = np.meshgrid(omega_s, omega_i, indexing='ij')
    OP = OS + OI
    dk = beta_p(OP) - beta_s(OS) - beta_s(OI)
    arg = dk * interaction_length_m / 2.0
    phi = np.sinc(arg / np.pi)
    return phi

def compute_biphoton_wavefunction(dispersion: dict, *, interaction_length_m: float=6e-05, pump_bandwidth_hz: float=1000000000000.0, n_freq: int=32, gamma_overlap: float=0.95, chi2_bar: float=1e-10) -> dict[str, Any]:
    omega_s0 = dispersion['omega_s_center']
    omega_p0 = dispersion['omega_p_center']
    bw = pump_bandwidth_hz * 2.0 * np.pi / 4.0
    omega_s = np.linspace(omega_s0 - bw, omega_s0 + bw, n_freq)
    omega_i = np.linspace(omega_s0 - bw, omega_s0 + bw, n_freq)
    delta_omega = pump_bandwidth_hz * 2.0 * np.pi
    OS, OI = np.meshgrid(omega_s, omega_i, indexing='ij')
    OP = OS + OI
    pump_env = np.exp(-((OP - omega_p0) / delta_omega) ** 2)
    norm_env = np.sqrt(np.trapezoid(np.trapezoid(pump_env ** 2, omega_i, axis=1), omega_s))
    pump_env = pump_env / (norm_env + 1e-30)
    n_p = dispersion.get('neff_pump', 2.4927)
    n_s = dispersion.get('neff_signal', 2.3941)
    n_i = n_s
    Z0 = 376.730313
    kappa = (omega_s0 * chi2_bar / (2.0 * C0)) * math.sqrt(2.0 * Z0 * gamma_overlap / (n_p * n_s * n_i))
    coupling = kappa * interaction_length_m
    phi = _phase_matching_function(omega_s, omega_i, coeff_F=dispersion['coeff_F'], coeff_S=dispersion['coeff_S'], interaction_length_m=interaction_length_m, omega_s_center=omega_s0, omega_p_center=omega_p0)
    jsa = pump_env * phi * coupling
    U, sv, Vh = np.linalg.svd(jsa)
    sv_norm = sv / (np.linalg.norm(sv) + 1e-30)
    sv2 = sv_norm ** 2
    sv2_pos = sv2[sv2 > 1e-12]
    purity = float(np.sum(sv2_pos ** 2))
    schmidt_num = float(1.0 / purity) if purity > 0 else float('inf')
    beta_alpha = float(sv_norm[0] ** 2 / sv_norm[1] ** 2) if len(sv_norm) > 1 and sv_norm[1] > 1e-30 else float('inf')
    lambda_s_nm = 2.0 * np.pi * C0 / omega_s / 1e-09
    lambda_i_nm = 2.0 * np.pi * C0 / omega_i / 1e-09
    return {'jsa': jsa, 'jsa_abs': np.abs(jsa), 'pump_envelope': pump_env, 'phase_matching': phi, 'omega_signal': omega_s, 'omega_idler': omega_i, 'lambda_signal_nm': lambda_s_nm, 'lambda_idler_nm': lambda_i_nm, 'schmidt_values': sv_norm.tolist(), 'purity': purity, 'schmidt_number': schmidt_num, 'beta_alpha': beta_alpha, 'interaction_length_m': interaction_length_m, 'pump_bandwidth_hz': pump_bandwidth_hz, 'chi2_bar': chi2_bar, 'gamma_overlap': gamma_overlap}

def compute_entanglement_metrics(bwf: dict) -> dict[str, float]:
    sv = np.array(bwf['schmidt_values'])
    sv = sv[sv > 1e-12]
    sv2 = sv ** 2
    sv2 /= sv2.sum()
    purity = float(np.sum(sv2 ** 2))
    K = float(1.0 / purity) if purity > 0 else float('inf')
    concurrence = float(2.0 * sv[0] * sv[1]) if len(sv) >= 2 else 0.0
    s_vn = float(-np.sum(sv2 * np.log2(sv2 + 1e-300)))
    herald_eff = float(sv2[0])
    g2 = float(2.0 * purity)
    brightness = float(np.sum(np.abs(np.array(bwf['jsa'])) ** 2))
    return {'schmidt_number': K, 'purity': purity, 'concurrence': concurrence, 'von_neumann_entropy_ebits': s_vn, 'heralding_efficiency': herald_eff, 'g2_zero_delay': g2, 'pair_generation_rate_arb': brightness}