from __future__ import annotations
import sys
from pathlib import Path
from typing import Any
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from simulation.waveguide_config import PhaseMatchingConfig, gvd_coefficient
from src.data_layout import resolve_profile_path
from src.dataset import WaveguideDataset, load_mat
C = 299792458.0
EPS0 = 8.8541878128e-12
HBAR = 1.054571817e-34

def _data_dir(profiles_dir: str | Path) -> Path:
    root = Path(profiles_dir).expanduser().resolve()
    return root.parent if root.name == 'profiles' else root

def load_mode_profile(width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int=1, profiles_dir: str | Path='data/profiles') -> dict[str, Any]:
    profiles_root = Path(profiles_dir).expanduser().resolve()
    data_dir = profiles_root.parent if profiles_root.name == 'profiles' else profiles_root
    path = resolve_profile_path(data_dir, width_nm, height_nm, wavelength_nm, mode_index)
    if path is None:
        raise FileNotFoundError(f'Missing profile W={width_nm} H={height_nm} wl={wavelength_nm} mode={mode_index}')
    return load_mat(path)

def _aggregate_neff(width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int, profiles_dir: str | Path) -> complex:
    data_dir = _data_dir(profiles_dir)
    table = load_mat(data_dir / f'neff_{wavelength_nm}.mat')
    widths = np.asarray(table['widths'], dtype=np.float64).reshape(-1)
    heights = np.asarray(table['heights'], dtype=np.float64).reshape(-1)
    neff = np.asarray(table['neff'], dtype=np.complex128)
    iw = int(np.argmin(np.abs(widths - width_nm * 1e-09)))
    ih = int(np.argmin(np.abs(heights - height_nm * 1e-09)))
    im = max(0, int(mode_index) - 1)
    if im >= neff.shape[2]:
        raise IndexError(f'Mode {mode_index} outside neff table size {neff.shape[2]}')
    return complex(neff[iw, ih, im])

def _real_scalar(profile: dict[str, Any], key: str, default: float=0.0) -> float:
    value = profile.get(key, default)
    arr = np.asarray(value).reshape(-1)
    return float(np.real(arr[0])) if arr.size > 0 else float(default)

def _spacing(profile: dict[str, Any]) -> tuple[float, float]:
    y = np.asarray(profile.get('y_grid', profile.get('y', [0, 1])), dtype=np.float64).reshape(-1)
    z = np.asarray(profile.get('z_grid', profile.get('z', [0, 1])), dtype=np.float64).reshape(-1)
    dy = abs(float(y[1] - y[0])) if y.size > 1 else 1.0
    dz = abs(float(z[1] - z[0])) if z.size > 1 else 1.0
    return (dy, dz)

def _align_fields(*fields: np.ndarray) -> tuple[np.ndarray, ...]:
    min_y = min((f.shape[0] for f in fields))
    min_z = min((f.shape[1] for f in fields))
    return tuple((f[:min_y, :min_z] for f in fields))

def effective_refractive_index(width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int=1, profiles_dir: str | Path='data/profiles') -> complex:
    try:
        profile = load_mode_profile(width_nm, height_nm, wavelength_nm, mode_index, profiles_dir)
        if 'neff' in profile:
            return complex(np.asarray(profile['neff']).reshape(-1)[0])
    except FileNotFoundError:
        pass
    return _aggregate_neff(width_nm, height_nm, wavelength_nm, mode_index, profiles_dir)

def propagation_constant(width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int=1, profiles_dir: str | Path='data/profiles') -> float:
    neff = effective_refractive_index(width_nm, height_nm, wavelength_nm, mode_index, profiles_dir).real
    return 2.0 * np.pi * neff / (wavelength_nm * 1e-09)

def effective_mode_area(width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int=1, profiles_dir: str | Path='data/profiles') -> float:
    profile = load_mode_profile(width_nm, height_nm, wavelength_nm, mode_index, profiles_dir)
    field = WaveguideDataset._field_magnitude(profile).astype(np.float64)
    dy, dz = _spacing(profile)
    intensity = np.abs(field) ** 2
    num = (np.sum(intensity) * dy * dz) ** 2
    den = np.sum(intensity ** 2) * dy * dz
    return float(num / den) if den > 0 else 0.0

def phase_mismatch(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, idler_wavelength_nm: int | None=None, pump_mode_index: int=1, signal_mode_index: int=1, idler_mode_index: int | None=None, profiles_dir: str | Path='data/profiles') -> float:
    idler_wavelength_nm = signal_wavelength_nm if idler_wavelength_nm is None else idler_wavelength_nm
    idler_mode_index = signal_mode_index if idler_mode_index is None else idler_mode_index
    beta_p = propagation_constant(width_nm, height_nm, pump_wavelength_nm, pump_mode_index, profiles_dir)
    beta_s = propagation_constant(width_nm, height_nm, signal_wavelength_nm, signal_mode_index, profiles_dir)
    beta_i = propagation_constant(width_nm, height_nm, idler_wavelength_nm, idler_mode_index, profiles_dir)
    return float(beta_p - beta_s - beta_i)

def group_velocity_mismatch(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, profiles_dir: str | Path='data/profiles') -> float:
    pump = load_mode_profile(width_nm, height_nm, pump_wavelength_nm, pump_mode_index, profiles_dir)
    signal = load_mode_profile(width_nm, height_nm, signal_wavelength_nm, signal_mode_index, profiles_dir)
    ng_key = 'ng_val'
    ng_p = _real_scalar(pump, ng_key) or _real_scalar(pump, 'ng')
    ng_s = _real_scalar(signal, ng_key) or _real_scalar(signal, 'ng')
    return (ng_p - ng_s) / C

def nonlinear_mode_overlap(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, idler_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, idler_mode_index: int=1, profiles_dir: str | Path='data/profiles') -> float:
    pump = load_mode_profile(width_nm, height_nm, pump_wavelength_nm, pump_mode_index, profiles_dir)
    signal = load_mode_profile(width_nm, height_nm, signal_wavelength_nm, signal_mode_index, profiles_dir)
    idler = load_mode_profile(width_nm, height_nm, idler_wavelength_nm, idler_mode_index, profiles_dir)
    dy, dz = _spacing(pump)
    d_a = dy * dz
    ep = np.abs(np.asarray(pump.get('Emag', 0.0), dtype=np.float64))
    es = np.abs(np.asarray(signal.get('Emag', 0.0), dtype=np.float64))
    ei = np.abs(np.asarray(idler.get('Emag', 0.0), dtype=np.float64))
    if ep.ndim < 2 or es.ndim < 2 or ei.ndim < 2:
        return 0.0
    norm_p = max(float(np.sum(ep ** 2) * d_a), 1e-30)
    norm_s = max(float(np.sum(es ** 2) * d_a), 1e-30)
    norm_i = max(float(np.sum(ei ** 2) * d_a), 1e-30)
    ez_p = np.asarray(pump.get('Ez', 0.0), dtype=complex).squeeze()
    ez_s = np.asarray(signal.get('Ez', 0.0), dtype=complex).squeeze()
    ez_i = np.asarray(idler.get('Ez', 0.0), dtype=complex).squeeze()
    if ez_p.ndim < 2 or ez_s.ndim < 2 or ez_i.ndim < 2:
        return 0.0
    ez_p, ez_s, ez_i = _align_fields(ez_p, ez_s, ez_i)
    num = float(np.abs(np.sum(np.conj(ez_p) * ez_s * ez_i) * d_a) ** 2)
    return num / (norm_p * norm_s * norm_i)

def normalized_conversion_efficiency(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, idler_mode_index: int | None=None, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, profiles_dir: str | Path='data/profiles') -> float:
    idler_mode_index = signal_mode_index if idler_mode_index is None else idler_mode_index
    overlap = nonlinear_mode_overlap(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, signal_wavelength_nm, pump_mode_index, signal_mode_index, idler_mode_index, profiles_dir)
    n_p = effective_refractive_index(width_nm, height_nm, pump_wavelength_nm, pump_mode_index, profiles_dir).real
    n_s = effective_refractive_index(width_nm, height_nm, signal_wavelength_nm, signal_mode_index, profiles_dir).real
    n_i = effective_refractive_index(width_nm, height_nm, signal_wavelength_nm, idler_mode_index, profiles_dir).real
    omega_s = 2.0 * np.pi * C / (signal_wavelength_nm * 1e-09)
    chi2 = chi2_pm_per_v * 1e-12
    return float(omega_s ** 2 * chi2 ** 2 * overlap / (8.0 * EPS0 * C ** 3 * n_p * n_s * n_i))
from simulation.spdc_metrics import spdc_pair_rate, find_mpm_mode_index, spdc_spectrum, pair_generation_rate, coincidence_to_accidental_ratio, g2_zero_heralded, heralding_efficiency, extract_mpm_metrics