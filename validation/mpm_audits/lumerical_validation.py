from dataclasses import dataclass
from pathlib import Path
from typing import Any

@dataclass
class ValidationRequest:
    width_nm: float
    height_nm: float
    length_um: float
    pump_mode_idx: int = 1
    signal_mode_idx: int = 1
    output_fsp: str = "validation.fsp"

def build_validation_project(request: ValidationRequest) -> None:
    from simulation.waveguide_config import WaveguideSimulationConfig
    from simulation.fdtd_simulation import FDTDSolver
    cfg = WaveguideSimulationConfig()
    cfg.core.width_m = request.width_nm * 1e-09
    cfg.core.height_m = request.height_nm * 1e-09
    cfg.core.interaction_length_m = request.length_um * 1e-06
    cfg.output_fsp = request.output_fsp
    solver = FDTDSolver(cfg)
    solver.build_waveguide(pump_mode_index=request.pump_mode_idx, signal_mode_index=request.signal_mode_idx)

def create_lumerical_source_script(design: dict[str, Any], data_dir: str | Path='./data', output_dir: str | Path='./output') -> str:
    d = Path(data_dir).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    nm_to_um = 0.001
    W_um = float(design.get('W_um', design.get('W_nm', 600) * nm_to_um))
    H_um = float(design.get('H_um', design.get('H_nm', 200) * nm_to_um))
    L_um = float(design.get('L_um', design.get('L_nm', 60000) * nm_to_um))
    L_um_eff = max(L_um, 10.0)
    mesh_x = float(design.get('mesh_x', W_um / 20.0))
    mesh_y = float(design.get('mesh_y', H_um / 15.0))
    mesh_z = float(design.get('mesh_z', min(L_um_eff / 60.0, 1.0)))
    simulation_time_fs = float(design.get('simulation_time_fs', min(L_um_eff * 10.0, 500000.0)))
    neff_guess = float(design.get('neff_guess', 2.0))
    num_trial_modes = int(design.get('num_trial_modes', 8))
    width_nm = int(round(W_um * 1000.0))
    height_nm = int(round(H_um * 1000.0))
    script = f'''\n# Lumerical FDTD / MODE validation script\n# NbOCl2 SPDC waveguide design\n# W = {W_um:.3f} um, H = {H_um:.3f} um, L = {L_um_eff:.1f} um\n\n# Material definitions\nnewmaterial = "NbOCl2_anisotropic";\naddmaterial("(n,k) Material");\nset("name", newmaterial);\nset("Refractive Index", {neff_guess:.4f});\n\n# Geometry setup\naddrect();\nset("name", "NbOCl2_waveguide");\nset("x", 0);\nset("x span", {L_um_eff:.1f});\nset("y", 0);\nset("y span", {W_um:.3f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um:.3f});\nset("material", newmaterial);\n\n# Substrate\naddrect();\nset("name", "SiO2_substrate");\nset("x", 0);\nset("x span", {L_um_eff:.1f});\nset("y", 0);\nset("y span", {W_um * 10:.1f});\nset("z min", -{H_um * 5:.1f});\nset("z max", 0);\nset("material", "SiO2 (Glass) - Palik");\n\n# FDE solver for mode analysis\naddfde();\nset("solver type", "2D X normal");\nset("x", 0);\nset("y", 0);\nset("y span", {W_um * 4:.1f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 4:.1f});\nset("wavelength", 0.775);\nset("number of trial modes", {num_trial_modes});\nset("mesh cells x", {max(2, int(mesh_x))});\nset("mesh cells y", {max(2, int(mesh_y))});\nset("mesh cells z", {max(2, int(mesh_z))});\nset("use max mesh step", 1);\nset("max mesh step", {min(mesh_x, mesh_y, mesh_z):.4f});\n\n# Mesh override\naddmesh();\nset("name", "fine_mesh_waveguide");\nset("x", 0);\nset("x span", {L_um_eff:.1f});\nset("y", 0);\nset("y span", {W_um * 1.2:.1f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 1.5:.1f});\nset("dx", {mesh_x:.4f});\nset("dy", {mesh_y:.4f});\nset("dz", {mesh_z:.4f});\n\n# Simulation boundaries\naddfdtd();\nset("dimension", "2D");\nset("x min", -{L_um_eff / 2:.1f});\nset("x max", {L_um_eff / 2:.1f});\nset("y min", -{W_um * 2:.1f});\nset("y max", {W_um * 2:.1f});\nset("z min", -{H_um * 2:.1f});\nset("z max", {H_um * 3:.1f});\nset("simulation time", {simulation_time_fs:.1f}e-15);\nset("mesh accuracy", 2);\n\n# Mode sources for pump, signal, idler\naddmode();\nset("name", "pump_source_775nm");\nset("injection axis", "x-axis");\nset("direction", "forward");\nset("x", -{L_um_eff / 2:.1f});\nset("y", 0);\nset("y span", {W_um * 1.5:.1f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 1.5:.1f});\nset("center wavelength", 0.775);\nset("wavelength span", 0);\n\naddmode();\nset("name", "signal_monitor_1550nm");\nset("injection axis", "x-axis");\nset("direction", "forward");\nset("x", -{L_um_eff / 2:.1f});\nset("y", 0);\nset("y span", {W_um * 1.5:.1f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 1.5:.1f});\nset("center wavelength", 1.55);\nset("wavelength span", 0);\n\n# Index monitors\naddindex();\nset("name", "index_profile");\nset("monitor type", "2D Z-normal");\nset("x", 0);\nset("x span", {L_um_eff:.1f});\nset("y", 0);\nset("y span", {W_um * 2:.1f});\nset("z", {H_um / 2:.3f});\n\naddindex();\nset("name", "index_profile_cross_section");\nset("monitor type", "2D X-normal");\nset("x", 0);\nset("y", 0);\nset("y span", {W_um * 2:.1f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 2:.1f});\n\n# Power monitors\naddpower();\nset("name", "transmission_monitor");\nset("monitor type", "2D Y-normal");\nset("x", 0);\nset("x span", {L_um_eff:.1f});\nset("y", 0);\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 2:.1f});\n\naddpower();\nset("name", "reflection_monitor");\nset("monitor type", "2D X-normal");\nset("x", -{L_um_eff / 2:.1f});\nset("y", 0);\nset("y span", {W_um * 2:.1f});\nset("z", {H_um / 2:.3f});\nset("z span", {H_um * 2:.1f});\n\n# Run simulation\nsave("{str(out / 'spdc_waveguide_validation.fsp')}");\nrun;\n'''
    return script

def parse_lumerical_mode_file(filepath: str | Path) -> dict[str, Any]:
    path = Path(filepath).expanduser().resolve()
    if not path.exists():
        return {'error': f'File not found: {path}'}
    content = path.read_text(encoding='utf-8')
    result: dict[str, Any] = {'filepath': str(path), 'modes': []}
    mode_blocks = re.split('Mode\\s+(\\d+)\\s+properties:', content)
    for i in range(1, len(mode_blocks), 2):
        mode_num = int(mode_blocks[i])
        block = mode_blocks[i + 1]
        mode_data: dict[str, Any] = {'mode_number': mode_num}
        patterns = {'effective_index': 'Effective\\s+index\\s*:\\s*([\\d.]+)', 'neff_real': 'n_eff_real\\s*=\\s*([\\d.]+)', 'neff_imag': 'n_eff_imag\\s*=\\s*([\\d.eE+-]+)', 'group_index': 'Group\\s+index\\s*:\\s*([\\d.]+)', 'loss_dB_per_m': 'Loss\\s*\\(dB/m\\)\\s*:\\s*([\\d.eE+-]+)', 'polarization': 'Polarization\\s*:\\s*(\\w+)', 'TE_fraction': 'TE\\s+fraction\\s*:\\s*([\\d.]+)'}
        for key, pattern in patterns.items():
            match = re.search(pattern, block)
            if match:
                try:
                    mode_data[key] = float(match.group(1))
                except ValueError:
                    mode_data[key] = match.group(1)
        if 'neff_real' in mode_data and 'neff_imag' not in mode_data:
            mode_data['neff'] = mode_data['neff_real']
        elif 'neff_real' in mode_data and 'neff_imag' in mode_data:
            mode_data['neff'] = complex(mode_data['neff_real'], mode_data['neff_imag'])
        if 'loss_dB_per_m' in mode_data:
            loss_db_m = float(mode_data['loss_dB_per_m'])
            if loss_db_m > 0:
                mode_data['propagation_loss_dB_per_cm'] = loss_db_m / 100.0
        result['modes'].append(mode_data)
    return result

def validate_against_lumerical(design: dict[str, Any], lumerical_results: dict[str, Any], tolerance_neff: float=0.01, tolerance_TE: float=0.05) -> dict[str, Any]:
    validation: dict[str, Any] = {'design': design, 'lumerical_results': lumerical_results, 'validation': {}, 'passed': True}
    if 'error' in lumerical_results:
        validation['passed'] = False
        validation['validation']['error'] = lumerical_results['error']
        return validation
    modes = lumerical_results.get('modes', [])
    if not modes:
        validation['passed'] = False
        validation['validation']['error'] = 'No modes found in Lumerical results'
        return validation
    wl_nm = int(design.get('wavelength_nm', 1550))
    profile_path = resolve_profile_path(Path('./data').expanduser().resolve(), int(design.get('W_nm', 600)), int(design.get('H_nm', 200)), wl_nm, int(design.get('mode_idx', 1)))
    if profile_path and profile_path.exists():
        from dataset import load_mat
        mat = load_mat(profile_path)
        predicted_neff = complex(mat.get('neff', 0.0))
        predicted_te = float(mat.get('te_fraction', 0.0))
    else:
        predicted_neff = complex(design.get('neff', 0.0))
        predicted_te = float(design.get('te_fraction', 0.0))
    best_match_idx = 0
    best_match_diff = float('inf')
    for i, mode in enumerate(modes):
        lumerical_neff = complex(mode.get('neff', mode.get('effective_index', 0.0)))
        lumerical_te = float(mode.get('TE_fraction', 0.0))
        neff_diff = abs(predicted_neff - lumerical_neff)
        te_diff = abs(predicted_te - lumerical_te)
        total_diff = neff_diff + te_diff
        if total_diff < best_match_diff:
            best_match_diff = total_diff
            best_match_idx = i
    best_mode = modes[best_match_idx]
    lumerical_neff = complex(best_mode.get('neff', best_mode.get('effective_index', 0.0)))
    lumerical_te = float(best_mode.get('TE_fraction', 0.0))
    neff_diff = abs(predicted_neff - lumerical_neff)
    te_diff = abs(predicted_te - lumerical_te)
    validation['validation']['neff_comparison'] = {'predicted': {'neff': str(predicted_neff), 'TE_fraction': predicted_te}, 'lumerical_best_match': {'neff': str(lumerical_neff), 'TE_fraction': lumerical_te, 'mode_number': best_mode.get('mode_number')}, 'neff_difference': neff_diff, 'TE_difference': te_diff, 'neff_tolerance': tolerance_neff, 'TE_tolerance': tolerance_TE, 'neff_passed': neff_diff < tolerance_neff, 'TE_passed': te_diff < tolerance_TE}
    if neff_diff >= tolerance_neff or te_diff >= tolerance_TE:
        validation['passed'] = False
    return validation

def generate_lumerical_validation_report(design: dict[str, Any], mode_file: str | Path | None=None, output_dir: str | Path='./output') -> Path:
    out = Path(output_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    script = create_lumerical_source_script(design, output_dir=output_dir)
    script_path = out / 'lumerical_validation_script.lsf'
    script_path.write_text(script, encoding='utf-8')
    lumerical_results: dict[str, Any] = {}
    if mode_file is not None:
        lumerical_results = parse_lumerical_mode_file(mode_file)
    validation = validate_against_lumerical(design, lumerical_results)
    report = {'design_parameters': design, 'lumerical_script': str(script_path), 'validation_results': validation, 'instructions': {'step_1': 'Open Lumerical FDTD/MODE', 'step_2': f'Load script: {str(script_path)}', 'step_3': 'Run the simulation', 'step_4': 'Export mode data and provide the file path to validate_against_lumerical()'}}
    report_path = out / 'lumerical_validation_report.json'
    report_path.write_text(json.dumps(report, indent=2, default=str), encoding='utf-8')
    return report_path
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generate Lumerical validation script')
    parser.add_argument('--design', type=str, default='{"W_nm": 600, "H_nm": 200, "L_um": 60}')
    parser.add_argument('--output_dir', type=str, default='./output')
    args = parser.parse_args()
    design = json.loads(args.design)
    report = generate_lumerical_validation_report(design, output_dir=args.output_dir)
    print(f'Validation report: {report}')