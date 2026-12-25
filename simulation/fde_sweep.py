from __future__ import annotations
import logging
import sys
from pathlib import Path
import numpy as np
import scipy.io
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from simulation.waveguide_config import DimensionSweepConfig, WaveguideSimulationConfig, load_nbocl2_nk_table
from simulation.fde_builder import build_session, resize_core, substrate_index, load_index_table
from simulation.fde_solver import run_eigenmode_solve, extract_profile, save_profile, reorder_modes_by_neff, filter_guided_modes
LOGGER = logging.getLogger(__name__)

def build_mode_project(sim_cfg: WaveguideSimulationConfig | None=None, sweep_cfg: DimensionSweepConfig | None=None) -> None:
    sim_cfg = sim_cfg or WaveguideSimulationConfig()
    sweep_cfg = sweep_cfg or DimensionSweepConfig()
    nk_table = load_nbocl2_nk_table(sim_cfg.material.measured_index_file)
    session = build_session(sim_cfg, sweep_cfg, nk_table)
    projects_dir = Path(__file__).resolve().parent / 'projects'
    projects_dir.mkdir(parents=True, exist_ok=True)
    project_path = projects_dir / Path(sweep_cfg.sweep_project_file).with_suffix('.lms').name
    session.save(str(project_path))
    session.close()

def run_dimension_sweep(sim_cfg: WaveguideSimulationConfig | None=None, sweep_cfg: DimensionSweepConfig | None=None, save_project: bool=True) -> Path:
    sim_cfg = sim_cfg or WaveguideSimulationConfig()
    sweep_cfg = sweep_cfg or DimensionSweepConfig()
    nk_table = load_nbocl2_nk_table(sim_cfg.material.measured_index_file)
    index_table = load_index_table(sim_cfg.material.measured_index_file)
    profiles_dir = (ROOT / sweep_cfg.profiles_dir).resolve() if not Path(sweep_cfg.profiles_dir).is_absolute() else Path(sweep_cfg.profiles_dir).expanduser().resolve()
    data_dir = profiles_dir.parent if profiles_dir.name == 'profiles' else profiles_dir
    data_dir.mkdir(parents=True, exist_ok=True)
    profiles_dir.mkdir(parents=True, exist_ok=True)
    widths_m = np.asarray(sweep_cfg.widths_nm, dtype=np.float64) * 1e-09
    heights_m = np.asarray(sweep_cfg.heights_nm, dtype=np.float64) * 1e-09
    shape = (len(sweep_cfg.widths_nm), len(sweep_cfg.heights_nm), int(sweep_cfg.num_modes))
    neff_tables = {int(wl): np.full(shape, np.nan, dtype=np.complex128) for wl in sweep_cfg.wavelengths_nm}
    ng_tables = {int(wl): np.zeros(shape, dtype=np.float64) for wl in sweep_cfg.wavelengths_nm}
    te_tables = {int(wl): np.full(shape, np.nan, dtype=np.float64) for wl in sweep_cfg.wavelengths_nm}
    loss_tables = {int(wl): np.full(shape, np.nan, dtype=np.float64) for wl in sweep_cfg.wavelengths_nm}
    projects_dir = Path(__file__).resolve().parent / 'projects'
    projects_dir.mkdir(parents=True, exist_ok=True)
    lms_path = str(projects_dir / Path(sweep_cfg.sweep_project_file).with_suffix('.lms').name)
    session = build_session(sim_cfg, sweep_cfg, nk_table)
    if save_project:
        session.save(lms_path)
    n_substrate = substrate_index(sim_cfg)
    try:
        for iw, width_nm in enumerate(sweep_cfg.widths_nm):
            for ih, height_nm in enumerate(sweep_cfg.heights_nm):
                resize_core(session, sim_cfg, width_nm * 1e-09, height_nm * 1e-09)
                for wavelength_nm in sweep_cfg.wavelengths_nm:
                    wl_key = int(wavelength_nm)
                    wl_m = wl_key * 1e-09
                    n_target = float(np.interp(wl_m, index_table[:, 0], index_table[:, 1]))
                    n_found = run_eigenmode_solve(session, wl_m, int(sweep_cfg.num_modes), n_target)
                    LOGGER.info('w=%s h=%s wl=%s -> %d mode(s) found', width_nm, height_nm, wl_key, n_found)
                    for mode_index in range(1, min(n_found, int(sweep_cfg.num_modes)) + 1):
                        im = mode_index - 1
                        try:
                            profile = extract_profile(session, int(width_nm), int(height_nm), wl_key, mode_index)
                            save_profile(profile, data_dir, int(width_nm), int(height_nm), wl_key, mode_index)
                            neff_tables[wl_key][iw, ih, im] = complex(np.asarray(profile['neff']).reshape(-1)[0])
                            ng_tables[wl_key][iw, ih, im] = float(np.asarray(profile['ng']).reshape(-1)[0])
                            te_tables[wl_key][iw, ih, im] = float(np.asarray(profile['te_fraction']).reshape(-1)[0])
                            loss_tables[wl_key][iw, ih, im] = float(np.asarray(profile['loss']).reshape(-1)[0])
                        except Exception as exc:
                            LOGGER.warning('Failed to extract mode w=%s h=%s wl=%s mode=%s: %s', width_nm, height_nm, wl_key, mode_index, exc)
                            neff_tables[wl_key][iw, ih, im] = np.nan
                            ng_tables[wl_key][iw, ih, im] = 0.0
                            te_tables[wl_key][iw, ih, im] = np.nan
                            loss_tables[wl_key][iw, ih, im] = np.nan
    finally:
        session.close()
    for wavelength_nm in sweep_cfg.wavelengths_nm:
        wl_key = int(wavelength_nm)
        neff_tables[wl_key], ng_tables[wl_key], te_tables[wl_key], loss_tables[wl_key] = reorder_modes_by_neff(neff_tables[wl_key], ng_tables[wl_key], te_tables[wl_key], loss_tables[wl_key])
        guided_mask = filter_guided_modes(neff_tables[wl_key], te_tables[wl_key], n_substrate=n_substrate, min_te_fraction=sweep_cfg.min_te_fraction)
        neff_guided = np.where(guided_mask, neff_tables[wl_key], np.nan)
        ng_guided = np.where(guided_mask, ng_tables[wl_key], 0.0)
        te_guided = np.where(guided_mask, te_tables[wl_key], 0.0)
        loss_guided = np.where(guided_mask, loss_tables[wl_key], 0.0)
        valid_count = int(np.isfinite(np.real(neff_guided)).sum())
        if valid_count == 0:
            raise RuntimeError(f"Sweep produced no valid guided neff values for {wl_key} nm; leaving existing {data_dir / f'neff_{wavelength_nm}.mat'} untouched.")
        scipy.io.savemat(data_dir / f'neff_{wavelength_nm}.mat', {'widths': widths_m.reshape(-1, 1), 'heights': heights_m.reshape(-1, 1), 'neff': neff_guided, 'ng': ng_guided, 'te_fraction': te_guided, 'loss': loss_guided, 'loss_dB_cm': loss_guided, 'n_substrate': n_substrate, 'guided_mask': guided_mask.astype(np.uint8)})
    return profiles_dir
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    try:
        run_dimension_sweep()
    except RuntimeError as exc:
        LOGGER.error(str(exc))
        sys.exit(1)