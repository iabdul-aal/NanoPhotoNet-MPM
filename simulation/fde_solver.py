from __future__ import annotations
import logging
from pathlib import Path
from typing import Any
import numpy as np
import scipy.io
from simulation.fde_builder import try_setanalysis
from validation.mpm_audits._compat import canonical_profile_relpath
LOGGER = logging.getLogger(__name__)
MAX_SOLVE_ATTEMPTS = 3
FDE_SOLVER_NAME = 'FDE'
CLAD_MARGIN_M = 5e-07

def gd(session: Any, obj_name: str, key: str) -> np.ndarray:
    return np.asarray(session.getdata(obj_name, key))

def gd_scalar(session: Any, obj_name: str, key: str) -> float:
    return float(np.real(gd(session, obj_name, key).reshape(-1)[0]))

def mode_card_names(mode_index: int) -> tuple[str, ...]:
    return (f'{FDE_SOLVER_NAME}::data::mode{mode_index}', f'mode{mode_index}')

def mode_data(session: Any, mode_index: int, key: str) -> np.ndarray:
    last_exc = None
    for card in mode_card_names(mode_index):
        try:
            return np.asarray(session.getdata(card, key))
        except Exception as exc:
            last_exc = exc
            continue
    try:
        session.selectmode(mode_index)
        return np.asarray(session.getdata(FDE_SOLVER_NAME, key))
    except Exception as exc:
        last_exc = exc
    raise KeyError(f'Could not read FDE mode {mode_index} data field {key!r}: {last_exc}')

def mode_scalar(session: Any, mode_index: int, *keys: str) -> float:
    for key in keys:
        try:
            value = float(np.real(mode_data(session, mode_index, key).reshape(-1)[0]))
            if np.isfinite(value):
                return value
        except Exception:
            continue
    return float('nan')

def scalar_or_nan(session: Any, obj_name: str, *keys: str) -> float:
    for key in keys:
        try:
            value = gd_scalar(session, obj_name, key)
            if np.isfinite(value):
                return value
        except Exception:
            continue
    return float('nan')

def invoke_findmodes(session: Any, wavelength_m: float, num_modes: int, n_target: float) -> int:
    session.switchtolayout()
    try_setanalysis(session, 'wavelength', wavelength_m)
    try_setanalysis(session, 'number of trial modes', int(num_modes))
    try_setanalysis(session, 'use max index', False)
    try_setanalysis(session, 'search', 'near n')
    try_setanalysis(session, 'n', float(n_target))
    try_setanalysis(session, 'calculate group index', True)
    try:
        n_found = session.findmodes()
        if n_found is not None:
            return int(np.asarray(n_found).reshape(-1)[0])
    except Exception:
        LOGGER.exception('FDE findmodes failed')
        return 0
    try:
        return int(np.asarray(session.nummodes()).reshape(-1)[0])
    except Exception:
        return int(extract_neffs_from_fde(session).size)

def run_eigenmode_solve(session: Any, wavelength_m: float, num_modes: int, n_target: float) -> int:
    for attempt in range(MAX_SOLVE_ATTEMPTS):
        n_found = invoke_findmodes(session, wavelength_m, num_modes, n_target)
        if n_found == 0:
            LOGGER.warning('findmodes returned 0')
            break
        neffs = extract_neffs_from_fde(session)
        if not modes_are_spurious(neffs, n_found, num_modes):
            return n_found
        LOGGER.warning('spurious modes detected, retrying')
    return n_found

def extract_neffs_from_fde(session: Any) -> np.ndarray:
    neffs = []
    try:
        n_modes = int(np.asarray(session.nummodes()).reshape(-1)[0])
    except Exception:
        n_modes = 0
    for mode_index in range(1, n_modes + 1):
        try:
            val = float(np.real(mode_data(session, mode_index, 'neff').reshape(-1)[0]))
        except Exception:
            continue
        if np.isfinite(val) and val > 1.0:
            neffs.append(val)
    return np.asarray(neffs, dtype=np.float64)

def modes_are_spurious(neffs: np.ndarray, n_found: int, num_modes: int) -> bool:
    if neffs.size < 3 or n_found < num_modes:
        return False
    rounded = np.round(neffs, 6)
    _, counts = np.unique(rounded, return_counts=True)
    return float(counts.max()) / max(neffs.size, 1) >= 0.7

def field_component(result: dict[str, Any], keys: tuple[str, ...], component: int, ny: int, nz: int) -> np.ndarray:
    arr = None
    for key in keys:
        if key in result:
            arr = np.asarray(result[key])
            break
    if arr is None:
        vector_key = 'E' if keys[0].startswith('E') else 'H'
        if vector_key in result:
            arr = np.asarray(result[vector_key])
    if arr is None:
        raise KeyError('Missing field')
    arr = np.asarray(arr)
    if arr.ndim >= 3 and arr.shape[-1] == 3:
        arr = np.take(arr, component, axis=-1)
    arr = arr.squeeze()
    if arr.size != ny * nz:
        raise ValueError('Field size mismatch')
    return arr.reshape(ny, nz)

def raw_field_component(session: Any, mode_index: int, key: str, ny: int, nz: int) -> np.ndarray:
    arr = mode_data(session, mode_index, key).squeeze()
    if arr.ndim == 2:
        if arr.shape == (nz, ny):
            arr = arr.T
    if arr.size != ny * nz:
        raise ValueError('Field size mismatch')
    return arr.reshape(ny, nz)

def te_fraction_x(ey: np.ndarray, ez: np.ndarray) -> float:
    transverse = np.sum(np.abs(ey) ** 2 + np.abs(ez) ** 2)
    if transverse <= 0:
        return float('nan')
    return float(np.sum(np.abs(ey) ** 2) / transverse)

def axis_weights(axis: np.ndarray) -> np.ndarray:
    vals = np.asarray(axis, dtype=np.float64).reshape(-1)
    if vals.size == 1:
        return np.ones(1, dtype=np.float64)
    edges = np.empty(vals.size + 1, dtype=np.float64)
    edges[1:-1] = 0.5 * (vals[:-1] + vals[1:])
    edges[0] = vals[0] - 0.5 * (vals[1] - vals[0])
    edges[-1] = vals[-1] + 0.5 * (vals[-1] - vals[-2])
    return np.abs(np.diff(edges))

def area_weights(y: np.ndarray, z: np.ndarray) -> np.ndarray:
    return axis_weights(y)[:, None] * axis_weights(z)[None, :]

def core_energy_fraction(y: np.ndarray, z: np.ndarray, intensity: np.ndarray, width_nm: int, height_nm: int) -> float:
    weights = area_weights(y, z)
    total = float(np.sum(intensity * weights))
    if total <= 0:
        return 0.0
    width_m = width_nm * 1e-09
    height_m = height_nm * 1e-09
    y_mask = (y >= 0.0) & (y <= height_m)
    z_mask = np.abs(z) <= width_m / 2.0
    if not (np.any(y_mask) and np.any(z_mask)):
        return 0.0
    return float(np.sum((intensity * weights)[np.ix_(y_mask, z_mask)]) / total)

def extract_profile(session: Any, width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int) -> dict[str, Any]:
    session.selectmode(mode_index)
    y = mode_data(session, mode_index, 'y').reshape(-1)
    z = mode_data(session, mode_index, 'x').reshape(-1)
    ny, nz = (len(y), len(z))
    ex_lum = raw_field_component(session, mode_index, 'Ex', ny, nz).astype(np.complex128)
    ey_lum = raw_field_component(session, mode_index, 'Ey', ny, nz).astype(np.complex128)
    ez_lum = raw_field_component(session, mode_index, 'Ez', ny, nz).astype(np.complex128)
    hx_lum = raw_field_component(session, mode_index, 'Hx', ny, nz).astype(np.complex128)
    hy_lum = raw_field_component(session, mode_index, 'Hy', ny, nz).astype(np.complex128)
    hz_lum = raw_field_component(session, mode_index, 'Hz', ny, nz).astype(np.complex128)
    
    px_lum = np.real(ey_lum * np.conj(hz_lum) - ez_lum * np.conj(hy_lum)).astype(np.float64)
    py_lum = np.real(ez_lum * np.conj(hx_lum) - ex_lum * np.conj(hz_lum)).astype(np.float64)
    pz_lum = np.real(ex_lum * np.conj(hy_lum) - ey_lum * np.conj(hx_lum)).astype(np.float64)
    
    ex = ez_lum
    ey = ey_lum
    ez = ex_lum
    hx = hz_lum
    hy = hy_lum
    hz = hx_lum
    px = pz_lum
    py = py_lum
    pz = px_lum
    
    neff = mode_scalar(session, mode_index, 'neff', 'effective index')
    ng = mode_scalar(session, mode_index, 'ng', 'group index')
    te_fraction = mode_scalar(session, mode_index, 'TE polarization fraction (Ey)', 'TE polarization fraction', 'te fraction')
    loss_dB_m = mode_scalar(session, mode_index, 'loss')
    mode_effective_area = mode_scalar(session, mode_index, 'mode effective area')
    if not (np.isfinite(neff) and neff > 1.0):
        raise ValueError('invalid neff')
    if not np.isfinite(te_fraction):
        te_fraction = te_fraction_x(ey, ez)
    emag = np.sqrt(np.abs(ex) ** 2 + np.abs(ey) ** 2 + np.abs(ez) ** 2)
    intensity = np.abs(emag) ** 2
    weights = area_weights(y, z)
    denominator = np.sum(intensity ** 2 * weights)
    numerator = np.sum(intensity * weights) ** 2
    aeff = float(numerator / denominator) if denominator > 0 else 0.0
    beta = 2.0 * np.pi * neff / (wavelength_nm * 1e-09)
    loss_dB_cm = loss_dB_m / 100.0 if np.isfinite(loss_dB_m) else float('nan')
    power_x_integral = float(np.sum(px * weights))
    core_fraction = core_energy_fraction(y, z, intensity, width_nm, height_nm)
    if not (np.isfinite(aeff) and aeff > 0.0):
        raise ValueError('invalid Aeff')
    if not (np.isfinite(core_fraction) and core_fraction > 0.0001):
        raise ValueError('mode not localized')
    return {'y': y, 'z': z, 'y_grid': y, 'z_grid': z, 'Ex': ex, 'Ey': ey, 'Ez': ez, 'Hx': hx, 'Hy': hy, 'Hz': hz, 'Px': px, 'Py': py, 'Pz': pz, 'Emag': emag.astype(np.float32), 'neff': np.atleast_1d(neff), 'ng': np.atleast_1d(ng), 'ng_val': np.atleast_1d(ng), 'loss': np.atleast_1d(loss_dB_cm), 'loss_val': np.atleast_1d(loss_dB_cm), 'loss_dB_m': np.atleast_1d(loss_dB_m), 'loss_dB_cm': np.atleast_1d(loss_dB_cm), 'te_fraction': np.atleast_1d(te_fraction), 'mode_effective_area': np.atleast_1d(mode_effective_area), 'Aeff': np.atleast_1d(aeff), 'Aeff_m2': np.atleast_1d(aeff), 'beta': np.atleast_1d(beta), 'beta_rad_per_m': np.atleast_1d(beta), 'power_x_integral': np.atleast_1d(power_x_integral), 'core_energy_fraction': np.atleast_1d(core_fraction), 'width_nm': np.atleast_1d(width_nm), 'height_nm': np.atleast_1d(height_nm), 'wl_nm': np.atleast_1d(wavelength_nm), 'mode_index': np.atleast_1d(mode_index)}

def save_profile(profile: dict[str, Any], data_dir: Path, width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int) -> Path:
    path = data_dir / canonical_profile_relpath(width_nm, height_nm, wavelength_nm, mode_index)
    path.parent.mkdir(parents=True, exist_ok=True)
    scipy.io.savemat(path, profile)
    return path

def filter_guided_modes(neff: np.ndarray, te_fraction: np.ndarray, n_substrate: float, min_te_fraction: float=0.5) -> np.ndarray:
    del te_fraction, min_te_fraction
    return np.isfinite(np.real(neff)) & (np.real(neff) > n_substrate)

def reorder_modes_by_neff(neff: np.ndarray, ng: np.ndarray, te_fraction: np.ndarray, loss: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    n_modes = neff.shape[2]
    for iw in range(neff.shape[0]):
        for ih in range(neff.shape[1]):
            vals = [(float(np.real(neff[iw, ih, m])), m) for m in range(n_modes) if np.isfinite(neff[iw, ih, m]) and np.real(neff[iw, ih, m]) > 1.0]
            vals.sort(reverse=True)
            neff_s = np.full(n_modes, np.nan, dtype=np.complex128)
            ng_s = np.zeros(n_modes, dtype=np.float64)
            te_s = np.full(n_modes, np.nan, dtype=np.float64)
            loss_s = np.full(n_modes, np.nan, dtype=np.float64)
            for rank, (_, orig_m) in enumerate(vals):
                neff_s[rank] = neff[iw, ih, orig_m]
                ng_s[rank] = ng[iw, ih, orig_m]
                te_s[rank] = te_fraction[iw, ih, orig_m]
                loss_s[rank] = loss[iw, ih, orig_m]
            neff[iw, ih, :] = neff_s
            ng[iw, ih, :] = ng_s
            te_fraction[iw, ih, :] = te_s
            loss[iw, ih, :] = loss_s
    return (neff, ng, te_fraction, loss)