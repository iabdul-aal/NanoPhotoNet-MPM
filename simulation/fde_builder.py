from __future__ import annotations
import logging
import os
import sys
from pathlib import Path
from typing import Any
import numpy as np
from simulation.waveguide_config import DimensionSweepConfig, WaveguideSimulationConfig, resolve_material_file
LOGGER = logging.getLogger(__name__)
CLAD_MARGIN_M = 5e-07
BC_X_MIN = 'PML'
BC_X_MAX = 'PML'
BC_Y_MIN = 'PML'
BC_Y_MAX = 'PML'
MESH_CELLS_X = 200
MESH_CELLS_Y = 200

def lumapi() -> Any:
    search_paths = []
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
    try:
        import warnings
        warnings.filterwarnings('ignore', category=SyntaxWarning)
        import lumapi
    except ImportError as exc:
        raise RuntimeError('lumapi is required for solver-backed simulation stages. Set LUMAPI_PATH to the Lumerical api/python directory, or run inside a configured solver Python environment.') from exc
    return lumapi

def hide_solver_window() -> bool:
    value = os.environ.get('LUMERICAL_HIDE', '1').strip().lower()
    return value not in {'0', 'false', 'no', 'off'}

def try_set(session: Any, prop: str, value: Any, *, named: str | None=None) -> bool:
    try:
        if named is None:
            session.set(prop, value)
        else:
            session.setnamed(named, prop, value)
        return True
    except Exception as exc:
        LOGGER.debug('Optional Lumerical property %s=%r was not accepted: %s', prop, value, exc)
        return False

def try_setanalysis(session: Any, prop: str, value: Any) -> bool:
    try:
        session.setanalysis(prop, value)
        return True
    except Exception as exc:
        LOGGER.debug('Optional FDE analysis property %s=%r was not accepted: %s', prop, value, exc)
        return False

def register_material(session: Any, cfg: WaveguideSimulationConfig, nk_table: np.ndarray) -> None:
    mat = cfg.material.name
    new_mat = session.addmaterial('Sampled data')
    session.setmaterial(new_mat, 'name', mat)
    session.setmaterial(mat, 'sampled data', nk_table)
    session.setmaterial(mat, 'color', np.array(cfg.material.rgba_color))

def mode_window(height_m: float, width_m: float, cfg: WaveguideSimulationConfig | None=None) -> tuple[float, float, float, float]:
    min_y_span = cfg.mode_window.y_span_m if cfg is not None else 0.0
    min_x_span = cfg.mode_window.z_span_m if cfg is not None else 0.0
    y_span = max(height_m + 2.0 * CLAD_MARGIN_M, min_y_span)
    y_center = height_m / 2.0
    x_span = max(width_m + 2.0 * CLAD_MARGIN_M, min_x_span)
    x_center = 0.0
    return (y_center, y_span, x_center, x_span)

def load_index_table(index_file: str | Path) -> np.ndarray:
    raw = np.loadtxt(resolve_material_file(index_file))
    mask = (raw[:, 0] >= 600.0) & (raw[:, 0] <= 1700.0)
    wl_m = raw[mask, 0] * 1e-09
    order = np.argsort(wl_m)
    return np.column_stack([wl_m[order], raw[mask, 1][order], raw[mask, 2][order]])

def build_session(cfg: WaveguideSimulationConfig, sweep_cfg: DimensionSweepConfig, nk_table: np.ndarray) -> Any:
    lum = lumapi()
    session = lum.MODE(hide=hide_solver_window())
    session.newproject()
    session.clear()
    max_width_m = max(sweep_cfg.widths_nm) * 1e-09
    max_height_m = max(sweep_cfg.heights_nm) * 1e-09
    _, max_y_span, _, max_x_span = mode_window(max_height_m, max_width_m, cfg)
    geo_x_span = max(max_width_m + 2.0 * CLAD_MARGIN_M + 5e-07, max_x_span)
    max_domain_bottom = max_height_m / 2.0 - max_y_span / 2.0
    sub_thickness = max(cfg.substrate.thickness_m, abs(max_domain_bottom))
    sub_y_ctr = -sub_thickness / 2.0
    session.addrect()
    session.set('name', 'substrate')
    session.set('z span', cfg.x_span_m)
    session.set('y', sub_y_ctr)
    session.set('y span', sub_thickness)
    session.set('x', 0.0)
    session.set('x span', geo_x_span)
    session.set('material', cfg.substrate.material_name)
    register_material(session, cfg, nk_table)
    if cfg.core.etch_fraction < 1.0:
        session.addrect()
        session.set('name', 'nbocl2_slab')
        session.set('z span', cfg.x_span_m)
        session.set('x', 0.0)
        session.set('x span', geo_x_span)
        session.set('material', cfg.material.name)
    session.addrect()
    session.set('name', 'nbocl2_core')
    session.set('z span', cfg.x_span_m)
    session.set('x', 0.0)
    session.set('material', cfg.material.name)
    y_ctr, y_span, x_ctr, x_span = mode_window(cfg.core.height_m, cfg.core.width_m, cfg)
    session.addfde()
    session.set('solver type', '2D Z normal')
    session.set('z', 0.0)
    session.set('y', y_ctr)
    session.set('y span', y_span)
    session.set('x', x_ctr)
    session.set('x span', x_span)
    session.set('background index', cfg.fdtd.background_index)
    session.set('x min bc', BC_X_MIN)
    session.set('x max bc', BC_X_MAX)
    session.set('y min bc', BC_Y_MIN)
    session.set('y max bc', BC_Y_MAX)
    session.set('mesh cells x', MESH_CELLS_X)
    session.set('mesh cells y', MESH_CELLS_Y)
    session.addmesh()
    session.set('name', 'mesh_core_override')
    session.set('z', 0.0)
    session.set('z span', cfg.x_span_m)
    session.set('based on a structure', 0)
    try_set(session, 'dz', cfg.mesh.resolution_m)
    session.set('dy', cfg.mesh.resolution_m)
    session.set('dx', cfg.mesh.resolution_m)
    resize_core(session, cfg, cfg.core.width_m, cfg.core.height_m)
    return session

def resize_core(session: Any, cfg: WaveguideSimulationConfig, width_m: float, height_m: float) -> None:
    etch = cfg.core.etch_fraction
    slab_t = height_m * (1.0 - etch)
    ridge_h = height_m * etch
    ridge_center = slab_t + ridge_h / 2.0
    pad = cfg.mesh.padding_m
    y_ctr, y_span, x_ctr, x_span = mode_window(height_m, width_m, cfg)
    session.switchtolayout()
    if etch < 1.0:
        session.setnamed('nbocl2_slab', 'y', slab_t / 2.0)
        session.setnamed('nbocl2_slab', 'y span', slab_t)
    session.setnamed('nbocl2_core', 'x span', width_m)
    session.setnamed('nbocl2_core', 'y span', ridge_h)
    session.setnamed('nbocl2_core', 'y', ridge_center)
    session.setnamed('mesh_core_override', 'y', ridge_center)
    session.setnamed('mesh_core_override', 'y span', ridge_h + 2.0 * pad)
    session.setnamed('mesh_core_override', 'x', 0.0)
    session.setnamed('mesh_core_override', 'x span', width_m + 2.0 * pad)
    session.setnamed('FDE', 'y', y_ctr)
    session.setnamed('FDE', 'y span', y_span)
    session.setnamed('FDE', 'x', x_ctr)
    session.setnamed('FDE', 'x span', x_span)

def substrate_index(cfg: WaveguideSimulationConfig) -> float:
    try:
        return float(cfg.substrate.refractive_index)
    except Exception:
        return 1.45