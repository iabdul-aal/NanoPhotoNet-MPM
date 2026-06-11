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

import logging

import os

import sys

from pathlib import Path

from typing import Any

from dataclasses import dataclass, field

import numpy as np

import scipy.io



logger = logging.getLogger(__name__)



C = 299792458.0



def resolve_material_file(index_file: str | Path) -> Path:

    path = Path(index_file).expanduser()

    module_dir = Path(__file__).resolve().parent

    data_dir = module_dir.parent / 'data'

    for candidate in (path, Path.cwd() / path, module_dir / path.name, data_dir / path.name):

        resolved = candidate.resolve()

        if resolved.exists():

            return resolved

    raise FileNotFoundError(f'Material index file not found: {index_file}')



def load_nbocl2_nk_table(index_file: str | Path, wl_min_nm: float = 600.0, wl_max_nm: float = 1700.0) -> np.ndarray:

    raw = np.loadtxt(resolve_material_file(index_file))

    mask = (raw[:, 0] >= wl_min_nm) & (raw[:, 0] <= wl_max_nm)

    wl_m = raw[mask, 0] * 1e-09

    freq = C / wl_m

    order = np.argsort(freq)

    eps = (raw[mask, 1][order] + 1j * raw[mask, 2][order]) ** 2

    return np.column_stack([freq[order], eps])



def load_index_table(index_file: str | Path) -> np.ndarray:

    raw = np.loadtxt(resolve_material_file(index_file))

    mask = (raw[:, 0] >= 600.0) & (raw[:, 0] <= 1700.0)

    wl_m = raw[mask, 0] * 1e-09

    order = np.argsort(wl_m)

    return np.column_stack([wl_m[order], raw[mask, 1][order], raw[mask, 2][order]])



@dataclass

class WaveguideSimulationConfig:

    measured_index_file: str = 'NbOCl2x-measured-index.txt'

    material_name: str = 'NbOCl2 MPM'

    rgba_color: tuple[float, float, float, float] = (0.2, 0.6, 1.0, 1.0)

    w_m: float = 8e-07

    h_m: float = 3e-07

    x_span_m: float = 1e-05

    etch_fraction: float = 1.0

    substrate_thickness_m: float = 2e-06

    substrate_material_name: str = 'SiO2 (Glass) - Palik'

    substrate_refractive_index: float = 1.44

    background_index: float = 1.0

    resolution_m: float = 5e-09

    padding_m: float = 1.5e-07

    mode_window_y_span_m: float = 4e-06

    mode_window_z_span_m: float = 4e-06



@dataclass

class DimensionSweepConfig:

    w_nm: list[int] = field(default_factory=lambda: list(range(200, 1100, 200)))

    h_nm: list[int] = field(default_factory=lambda: list(range(200, 1100, 200)))

    wl_nm: list[int] = field(default_factory=lambda: [775, 1550])

    m: int = 6

    profiles_dir: str = 'profiles'



def lumapi() -> Any:

    search_paths: list[Path] = []

    env_path = os.environ.get('LUMAPI_PATH')

    if env_path:

        search_paths.append(Path(env_path))

    for root in (Path('C:\\Program Files\\Lumerical'), Path('C:\\Program Files (x86)\\Lumerical')):

        if root.exists():

            for version_dir in sorted(root.glob('v*'), reverse=True):

                search_paths.append(version_dir / 'api' / 'python')

    for root in (Path('C:\\Program Files\\Ansys Inc'), Path('C:\\Program Files (x86)\\Ansys Inc')):

        if root.exists():

            for candidate in sorted(root.glob('v*\\Lumerical\\api\\python'), reverse=True):

                search_paths.append(candidate)

    for candidate in search_paths:

        if candidate.exists() and str(candidate) not in sys.path:

            sys.path.append(str(candidate))

    import warnings

    warnings.filterwarnings('ignore', category=SyntaxWarning)

    import lumapi as _lumapi

    return _lumapi



def hide_solver_window() -> bool:

    value = os.environ.get('LUMERICAL_HIDE', '1').strip().lower()

    return value not in {'0', 'false', 'no', 'off'}



def try_set(session: Any, prop: str, value: Any, *, named: str | None = None) -> bool:

    try:

        if named is None:

            session.set(prop, value)

        else:

            session.setnamed(named, prop, value)

        return True

    except Exception:

        return False



def try_setanalysis(session: Any, prop: str, value: Any) -> bool:

    try:

        session.setanalysis(prop, value)

        return True

    except Exception:

        return False



def register_material(session: Any, cfg: WaveguideSimulationConfig, nk_table: np.ndarray) -> None:

    mat = cfg.material_name

    new_mat = session.addmaterial('Sampled data')

    session.setmaterial(new_mat, 'name', mat)

    session.setmaterial(mat, 'sampled data', nk_table)

    session.setmaterial(mat, 'color', np.array(cfg.rgba_color))



def mode_window(h_m: float, w_m: float, cfg: WaveguideSimulationConfig) -> tuple[float, float, float, float]:

    y_span = max(h_m + 1e-06, cfg.mode_window_y_span_m)

    x_span = max(w_m + 1e-06, cfg.mode_window_z_span_m)

    return (h_m / 2.0, y_span, 0.0, x_span)



def build_session(cfg: WaveguideSimulationConfig, sweep_cfg: DimensionSweepConfig, nk_table: np.ndarray) -> Any:

    lum = lumapi()

    session = lum.MODE(hide=hide_solver_window())

    session.newproject()

    session.clear()

    max_w_m = max(sweep_cfg.w_nm) * 1e-09

    max_h_m = max(sweep_cfg.h_nm) * 1e-09

    _, max_y_span, _, max_x_span = mode_window(max_h_m, max_w_m, cfg)

    geo_x_span = max(max_w_m + 1.5e-06, max_x_span)

    max_domain_bottom = max_h_m / 2.0 - max_y_span / 2.0

    sub_thickness = max(cfg.substrate_thickness_m, abs(max_domain_bottom))

    session.addrect()

    session.set('name', 'substrate')

    session.set('z span', cfg.x_span_m)

    session.set('y', -sub_thickness / 2.0)

    session.set('y span', sub_thickness)

    session.set('x', 0.0)

    session.set('x span', geo_x_span)

    session.set('material', cfg.substrate_material_name)

    register_material(session, cfg, nk_table)

    if cfg.etch_fraction < 1.0:

        session.addrect()

        session.set('name', 'nbocl2_slab')

        session.set('z span', cfg.x_span_m)

        session.set('x', 0.0)

        session.set('x span', geo_x_span)

        session.set('material', cfg.material_name)

    session.addrect()

    session.set('name', 'nbocl2_core')

    session.set('z span', cfg.x_span_m)

    session.set('x', 0.0)

    session.set('material', cfg.material_name)

    y_ctr, y_span, x_ctr, x_span = mode_window(cfg.h_m, cfg.w_m, cfg)

    session.addfde()

    session.set('solver type', '2D Z normal')

    session.set('z', 0.0)

    session.set('y', y_ctr)

    session.set('y span', y_span)

    session.set('x', x_ctr)

    session.set('x span', x_span)

    session.set('background index', cfg.background_index)

    for bc in ('x min bc', 'x max bc', 'y min bc', 'y max bc'):

        session.set(bc, 'PML')

    session.set('mesh cells x', 200)

    session.set('mesh cells y', 200)

    session.addmesh()

    session.set('name', 'mesh_core_override')

    session.set('z', 0.0)

    session.set('z span', cfg.x_span_m)

    session.set('based on a structure', 0)

    try_set(session, 'dz', cfg.resolution_m)

    session.set('dy', cfg.resolution_m)

    session.set('dx', cfg.resolution_m)

    resize_core(session, cfg, cfg.w_m, cfg.h_m)

    return session



def resize_core(session: Any, cfg: WaveguideSimulationConfig, w_m: float, h_m: float) -> None:

    etch = cfg.etch_fraction

    slab_t = h_m * (1.0 - etch)

    ridge_h = h_m * etch

    ridge_center = slab_t + ridge_h / 2.0

    pad = cfg.padding_m

    y_ctr, y_span, x_ctr, x_span = mode_window(h_m, w_m, cfg)

    session.switchtolayout()

    if etch < 1.0:

        session.setnamed('nbocl2_slab', 'y', slab_t / 2.0)

        session.setnamed('nbocl2_slab', 'y span', slab_t)

    session.setnamed('nbocl2_core', 'x span', w_m)

    session.setnamed('nbocl2_core', 'y span', ridge_h)

    session.setnamed('nbocl2_core', 'y', ridge_center)

    session.setnamed('mesh_core_override', 'y', ridge_center)

    session.setnamed('mesh_core_override', 'y span', ridge_h + 2.0 * pad)

    session.setnamed('mesh_core_override', 'x', 0.0)

    session.setnamed('mesh_core_override', 'x span', w_m + 2.0 * pad)

    session.setnamed('FDE', 'y', y_ctr)

    session.setnamed('FDE', 'y span', y_span)

    session.setnamed('FDE', 'x', x_ctr)

    session.setnamed('FDE', 'x span', x_span)



def substrate_index(cfg: WaveguideSimulationConfig) -> float:

    try:

        return float(cfg.substrate_refractive_index)

    except Exception:

        return 1.45



def mode_card_names(m_val: int) -> tuple[str, ...]:

    return (f'FDE::data::mode{m_val}', f'mode{m_val}')



def mode_data(session: Any, m_val: int, key: str) -> np.ndarray:

    last_exc: Exception | None = None

    for card in mode_card_names(m_val):

        try:

            return np.asarray(session.getdata(card, key))

        except Exception as exc:

            last_exc = exc

    try:

        session.selectmode(m_val)

        return np.asarray(session.getdata('FDE', key))

    except Exception as exc:

        last_exc = exc

    raise KeyError(f'Could not read FDE mode {m_val} field {key!r}: {last_exc}')



def mode_scalar(session: Any, m_val: int, *keys: str) -> float:

    for key in keys:

        try:

            value = float(np.real(mode_data(session, m_val, key).reshape(-1)[0]))

            if np.isfinite(value):

                return value

        except Exception:

            continue

    return float('nan')



def invoke_findmodes(session: Any, wl_m: float, m_max: int, n_target: float) -> int:

    session.switchtolayout()

    try_setanalysis(session, 'wavelength', wl_m)

    try_setanalysis(session, 'number of trial modes', int(m_max))

    try_setanalysis(session, 'use max index', True)

    try_setanalysis(session, 'search', 'near n')

    try_setanalysis(session, 'n', float(n_target))

    try_setanalysis(session, 'calculate group index', True)

    try:

        n_found = session.findmodes()

        if n_found is not None:

            return int(np.asarray(n_found).reshape(-1)[0])

    except Exception:

        return 0

    try:

        return int(np.asarray(session.nummodes()).reshape(-1)[0])

    except Exception:

        return int(extract_neffs_from_fde(session).size)



def run_eigenmode_solve(session: Any, wl_m: float, m_max: int, n_target: float) -> int:

    n_found = 0

    for _ in range(3):

        n_found = invoke_findmodes(session, wl_m, m_max, n_target)

        if n_found == 0:

            break

        neffs = extract_neffs_from_fde(session)

        if not modes_are_spurious(neffs, n_found, m_max):

            return n_found

    return n_found



def extract_neffs_from_fde(session: Any) -> np.ndarray:

    neffs: list[float] = []

    try:

        n_modes = int(np.asarray(session.nummodes()).reshape(-1)[0])

    except Exception:

        n_modes = 0

    for m_val in range(1, n_modes + 1):

        try:

            val = float(np.real(mode_data(session, m_val, 'neff').reshape(-1)[0]))

        except Exception:

            continue

        if np.isfinite(val) and val > 1.0:

            neffs.append(val)

    return np.asarray(neffs, dtype=np.float64)



def modes_are_spurious(neffs: np.ndarray, n_found: int, m_max: int) -> bool:

    if neffs.size < 3 or n_found < m_max:

        return False

    _, counts = np.unique(np.round(neffs, 6), return_counts=True)

    return float(counts.max()) / max(neffs.size, 1) >= 0.7



def raw_field_component(session: Any, m_val: int, key: str, ny: int, nz: int) -> np.ndarray:

    arr = mode_data(session, m_val, key).squeeze()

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



def core_energy_fraction(y: np.ndarray, z: np.ndarray, intensity: np.ndarray, w_nm: int, h_nm: int) -> float:

    weights = area_weights(y, z)

    total = float(np.sum(intensity * weights))

    if total <= 0:

        return 0.0

    w_m = w_nm * 1e-09

    h_m = h_nm * 1e-09

    y_mask = (y >= 0.0) & (y <= h_m)

    z_mask = np.abs(z) <= w_m / 2.0

    if not (np.any(y_mask) and np.any(z_mask)):

        return 0.0

    return float(np.sum((intensity * weights)[np.ix_(y_mask, z_mask)]) / total)



def extract_profile(session: Any, w_nm: int, h_nm: int, wl_nm: int, m_val: int) -> dict[str, Any]:

    session.selectmode(m_val)

    y = mode_data(session, m_val, 'y').reshape(-1)

    z = mode_data(session, m_val, 'x').reshape(-1)

    ny, nz = len(y), len(z)

    ex_lum = raw_field_component(session, m_val, 'Ex', ny, nz).astype(np.complex128)

    ey_lum = raw_field_component(session, m_val, 'Ey', ny, nz).astype(np.complex128)

    ez_lum = raw_field_component(session, m_val, 'Ez', ny, nz).astype(np.complex128)

    hx_lum = raw_field_component(session, m_val, 'Hx', ny, nz).astype(np.complex128)

    hy_lum = raw_field_component(session, m_val, 'Hy', ny, nz).astype(np.complex128)

    hz_lum = raw_field_component(session, m_val, 'Hz', ny, nz).astype(np.complex128)

    px = np.real(ex_lum * np.conj(hy_lum) - ey_lum * np.conj(hx_lum)).astype(np.float64)

    py = np.real(ez_lum * np.conj(hx_lum) - ex_lum * np.conj(hz_lum)).astype(np.float64)

    pz = np.real(ey_lum * np.conj(hz_lum) - ez_lum * np.conj(hy_lum)).astype(np.float64)

    ex, ey, ez = ez_lum, ey_lum, ex_lum

    hx, hy, hz = hz_lum, hy_lum, hx_lum

    neff = mode_scalar(session, m_val, 'neff', 'effective index')

    ng = mode_scalar(session, m_val, 'ng', 'group index')

    te_frac = mode_scalar(session, m_val, 'TE polarization fraction (Ey)', 'TE polarization fraction', 'te fraction')

    loss_dB_m = mode_scalar(session, m_val, 'loss')

    mode_eff_area = mode_scalar(session, m_val, 'mode effective area')

    if not (np.isfinite(neff) and neff > 1.0):

        raise ValueError('invalid neff')

    if not np.isfinite(te_frac):

        te_frac = te_fraction_x(ey, ez)

    emag = np.sqrt(np.abs(ex) ** 2 + np.abs(ey) ** 2 + np.abs(ez) ** 2)

    intensity = np.abs(emag) ** 2

    weights = area_weights(y, z)

    denominator = np.sum(intensity ** 2 * weights)

    numerator = np.sum(intensity * weights) ** 2

    aeff = float(numerator / denominator) if denominator > 0 else 0.0

    beta = 2.0 * np.pi * neff / (wl_nm * 1e-09)

    loss_dB_cm = loss_dB_m / 100.0 if np.isfinite(loss_dB_m) else float('nan')

    core_frac = core_energy_fraction(y, z, intensity, w_nm, h_nm)

    if not (np.isfinite(aeff) and aeff > 0.0):

        raise ValueError('invalid Aeff')

    if not (np.isfinite(core_frac) and core_frac > 0.0001):

        raise ValueError('mode not localized')

    return {

        'y': y, 'z': z, 'ex': ex, 'ey': ey, 'ez': ez, 'hx': hx, 'hy': hy, 'hz': hz,

        'px': px, 'py': py, 'pz': pz, 'emag': emag.astype(np.float32),

        'neff': np.atleast_1d(neff), 'ng': np.atleast_1d(ng),

        'loss': np.atleast_1d(loss_dB_cm), 'te_fraction': np.atleast_1d(te_frac),

        'mode_effective_area': np.atleast_1d(mode_eff_area), 'aeff': np.atleast_1d(aeff),

        'beta': np.atleast_1d(beta), 'power_x_integral': np.atleast_1d(float(np.sum(px * weights))),

        'core_energy_fraction': np.atleast_1d(core_frac),

        'w': np.atleast_1d(w_nm), 'h': np.atleast_1d(h_nm),

        'wl': np.atleast_1d(wl_nm), 'm': np.atleast_1d(m_val)

    }



def canonical_profile_relpath(w: int, h: int, wl: int, m: int) -> str:

    return f"profiles/w{w}nm_h{h}nm/profile_w{w}nm_h{h}nm_wl{wl}nm_m{m}.mat"



def save_profile(profile: dict[str, Any], data_dir: Path, w: int, h: int, wl: int, m: int) -> Path:

    path = data_dir / canonical_profile_relpath(w, h, wl, m)

    path.parent.mkdir(parents=True, exist_ok=True)

    scipy.io.savemat(path, profile)

    return path



def filter_guided_modes(neff: np.ndarray, n_substrate: float) -> np.ndarray:

    return np.isfinite(np.real(neff)) & (np.real(neff) > n_substrate)



def reorder_modes_by_neff(neff: np.ndarray, ng: np.ndarray, te_fraction: np.ndarray, loss: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:

    n_modes = neff.shape[2]

    for iw in range(neff.shape[0]):

        for ih in range(neff.shape[1]):

            vals = sorted(

                [(float(np.real(neff[iw, ih, mi])), mi) for mi in range(n_modes) if np.isfinite(neff[iw, ih, mi]) and np.real(neff[iw, ih, mi]) > 1.0],

                reverse=True

            )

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

    return neff, ng, te_fraction, loss



def run_dimension_sweep(sim_cfg: WaveguideSimulationConfig | None = None, sweep_cfg: DimensionSweepConfig | None = None) -> Path:

    sim_cfg = sim_cfg or WaveguideSimulationConfig()

    sweep_cfg = sweep_cfg or DimensionSweepConfig()

    nk_table = load_nbocl2_nk_table(sim_cfg.measured_index_file)

    index_table = load_index_table(sim_cfg.measured_index_file)

    data_dir = Path(__file__).resolve().parent.parent / 'data'

    profiles_dir = data_dir / sweep_cfg.profiles_dir

    profiles_dir.mkdir(parents=True, exist_ok=True)

    w_m = np.asarray(sweep_cfg.w_nm, dtype=np.float64) * 1e-09

    h_m = np.asarray(sweep_cfg.h_nm, dtype=np.float64) * 1e-09

    shape = (len(sweep_cfg.w_nm), len(sweep_cfg.h_nm), int(sweep_cfg.m))

    neff_tables = {int(wl): np.full(shape, np.nan, dtype=np.complex128) for wl in sweep_cfg.wl_nm}

    ng_tables = {int(wl): np.zeros(shape, dtype=np.float64) for wl in sweep_cfg.wl_nm}

    te_tables = {int(wl): np.full(shape, np.nan, dtype=np.float64) for wl in sweep_cfg.wl_nm}

    loss_tables = {int(wl): np.full(shape, np.nan, dtype=np.float64) for wl in sweep_cfg.wl_nm}

    session = build_session(sim_cfg, sweep_cfg, nk_table)

    n_sub = substrate_index(sim_cfg)

    try:

        for iw, w_nm in enumerate(sweep_cfg.w_nm):

            for ih, h_nm in enumerate(sweep_cfg.h_nm):

                resize_core(session, sim_cfg, w_nm * 1e-09, h_nm * 1e-09)

                for wl_nm_val in sweep_cfg.wl_nm:

                    wl_key = int(wl_nm_val)

                    wl_m = wl_key * 1e-09

                    n_target = float(np.interp(wl_m, index_table[:, 0], index_table[:, 1]))

                    n_found = run_eigenmode_solve(session, wl_m, int(sweep_cfg.m), n_target)

                    for m_val in range(1, min(n_found, int(sweep_cfg.m)) + 1):

                        im = m_val - 1

                        try:

                            profile = extract_profile(session, int(w_nm), int(h_nm), wl_key, m_val)

                            save_profile(profile, data_dir, int(w_nm), int(h_nm), wl_key, m_val)

                            neff_tables[wl_key][iw, ih, im] = complex(np.asarray(profile['neff']).reshape(-1)[0])

                            ng_tables[wl_key][iw, ih, im] = float(np.asarray(profile['ng']).reshape(-1)[0])

                            te_tables[wl_key][iw, ih, im] = float(np.asarray(profile['te_fraction']).reshape(-1)[0])

                            loss_tables[wl_key][iw, ih, im] = float(np.asarray(profile['loss']).reshape(-1)[0])

                        except Exception:

                            neff_tables[wl_key][iw, ih, im] = np.nan

                            ng_tables[wl_key][iw, ih, im] = 0.0

                            te_tables[wl_key][iw, ih, im] = np.nan

                            loss_tables[wl_key][iw, ih, im] = np.nan

    finally:

        session.close()

    for wl_nm_val in sweep_cfg.wl_nm:

        wl_key = int(wl_nm_val)

        neff_tables[wl_key], ng_tables[wl_key], te_tables[wl_key], loss_tables[wl_key] = reorder_modes_by_neff(

            neff_tables[wl_key], ng_tables[wl_key], te_tables[wl_key], loss_tables[wl_key]

        )

        guided = filter_guided_modes(neff_tables[wl_key], n_sub)

        scipy.io.savemat(data_dir / f'neff_{wl_nm_val}.mat', {

            'w': w_m.reshape(-1, 1), 'h': h_m.reshape(-1, 1), 'wl': wl_nm_val,

            'neff': np.where(guided, neff_tables[wl_key], np.nan),

            'ng': np.where(guided, ng_tables[wl_key], 0.0),

            'te_fraction': np.where(guided, te_tables[wl_key], 0.0),

            'loss': np.where(guided, loss_tables[wl_key], 0.0),

            'n_substrate': n_sub, 'guided_mask': guided.astype(np.uint8)

        })

    return profiles_dir



if __name__ == '__main__':

    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

    run_dimension_sweep()

