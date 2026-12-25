from __future__ import annotations
import sys
from pathlib import Path
from typing import Any
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from simulation.waveguide_config import chi2_tensor_lumerical, load_nbocl2_nk_table, WaveguideSimulationConfig

class FDTDSolver:

    def __init__(self, cfg: WaveguideSimulationConfig | None=None):
        self.cfg = cfg or WaveguideSimulationConfig()
        self.session = None

    def _lumapi(self) -> Any:
        for candidate in (Path('C:\\Program Files\\Lumerical\\v234\\api\\python'), Path('C:\\Program Files\\Lumerical\\v233\\api\\python'), Path('C:\\Program Files\\Lumerical\\v232\\api\\python'), Path('C:\\Program Files\\Lumerical\\v231\\api\\python')):
            if candidate.exists() and str(candidate) not in sys.path:
                sys.path.append(str(candidate))
        try:
            import warnings
            warnings.filterwarnings('ignore', category=SyntaxWarning)
            import lumapi
        except ImportError as exc:
            raise RuntimeError('Lumerical lumapi required. Run inside a configured Lumerical Python environment.') from exc
        return lumapi

    def _register_material(self, nk_table: np.ndarray) -> None:
        mat = self.cfg.material.name
        new_mat = self.session.addmaterial('Sampled data')
        self.session.setmaterial(new_mat, 'name', mat)
        self.session.setmaterial(mat, 'sampled data', nk_table)
        self.session.setmaterial(mat, 'color', np.array(self.cfg.material.rgba_color))
        chi2_val = float(self.cfg.material.chi2_d11_pm_per_v) * 1e-12
        new_mat_chi2 = self.session.addmaterial('Chi2')
        self.session.setmaterial(new_mat_chi2, 'name', f'{mat}_chi2')
        self.session.setmaterial(f'{mat}_chi2', 'base material', mat)
        self.session.setmaterial(f'{mat}_chi2', 'χ 2', chi2_val)

    def _add_substrate(self) -> None:
        fdtd_bottom = self.cfg.substrate_fdtd_bottom_m
        sub_y_span = abs(fdtd_bottom)
        sub_y_ctr = fdtd_bottom / 2.0
        self.session.addrect()
        self.session.set('name', 'substrate')
        self.session.set('x', 0.0)
        self.session.set('x span', self.cfg.x_span_m)
        self.session.set('y', sub_y_ctr)
        self.session.set('y span', sub_y_span)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.fdtd.z_span_m)
        self.session.set('material', self.cfg.substrate.material_name)

    def _add_slab_layer(self) -> None:
        if self.cfg.core.etch_fraction >= 1.0:
            return
        slab_t = self.cfg.core.slab_thickness_m
        self.session.addrect()
        self.session.set('name', 'nbocl2_slab')
        self.session.set('x', 0.0)
        self.session.set('x span', self.cfg.x_span_m)
        self.session.set('y', slab_t / 2.0)
        self.session.set('y span', slab_t)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.fdtd.z_span_m)
        self.session.set('material', f'{self.cfg.material.name}_chi2')

    def _add_waveguide_core(self) -> None:
        self.session.addrect()
        self.session.set('name', 'nbocl2_core')
        self.session.set('x', 0.0)
        self.session.set('x span', self.cfg.x_span_m)
        self.session.set('y', self.cfg.core.ridge_center_y_m)
        self.session.set('y span', self.cfg.core.ridge_height_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.core.width_m)
        self.session.set('material', f'{self.cfg.material.name}_chi2')

    def _add_fdtd_region(self) -> None:
        y_center = self.cfg.fdtd_y_center_m
        self.session.addfdtd()
        self.session.set('x', 0.0)
        self.session.set('x span', self.cfg.x_span_m)
        self.session.set('y', y_center)
        self.session.set('y span', self.cfg.fdtd.y_span_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.fdtd.z_span_m)
        self.session.set('simulation time', self.cfg.fdtd.simulation_time_s)
        self.session.set('index', self.cfg.fdtd.background_index)
        self.session.set('mesh accuracy', self.cfg.fdtd.mesh_accuracy)
        self.session.eval('nonorm;')
        for bc in ('x min bc', 'x max bc', 'y min bc', 'y max bc', 'z min bc', 'z max bc'):
            self.session.set(bc, 'PML')

    def _add_mesh_override(self) -> None:
        pad = self.cfg.mesh.padding_m
        self.session.addmesh()
        self.session.set('name', 'mesh_core_override')
        self.session.set('x', 0.0)
        self.session.set('x span', self.cfg.x_span_m)
        self.session.set('y', self.cfg.core.ridge_center_y_m)
        self.session.set('y span', self.cfg.core.ridge_height_m + pad)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.core.width_m + pad)
        self.session.set('dx', self.cfg.mesh.resolution_m)
        self.session.set('dy', self.cfg.mesh.resolution_m)
        self.session.set('dz', self.cfg.mesh.resolution_m)

    def _add_mode_source(self, source_name: str, wavelength_m: float, mode_index: int, x_offset_m: float=5e-07) -> None:
        y_center = self.cfg.fdtd_y_center_m
        self.session.addmode()
        self.session.set('name', source_name)
        self.session.set('injection axis', 'x-axis')
        self.session.set('direction', 'forward')
        self.session.set('amplitude', 10000000.0)
        self.session.set('x', -self.cfg.x_span_m / 2.0 + x_offset_m)
        self.session.set('y', y_center)
        self.session.set('y span', self.cfg.mode_window.y_span_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.mode_window.z_span_m)
        self.session.set('wavelength start', wavelength_m)
        self.session.set('wavelength stop', wavelength_m)
        self.session.set('number of trial modes', self.cfg.mode_window.num_trial_modes)
        self.session.set('mode selection', 'user select')
        self.session.set('selected mode number', mode_index)

    def _add_field_monitor(self, name: str='cross_section_monitor') -> None:
        y_center = self.cfg.fdtd_y_center_m
        self.session.addpower()
        self.session.set('name', name)
        self.session.set('monitor type', '2D x-normal')
        self.session.set('x', 0.0)
        self.session.set('y', y_center)
        self.session.set('y span', self.cfg.mode_window.y_span_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.mode_window.z_span_m)
        for component in ('Ex', 'Ey', 'Ez', 'Hx', 'Hy', 'Hz'):
            self.session.set(f'output {component}', 1)

    def _add_profile_monitor(self, wavelength_m: float, name: str='profile_monitor') -> None:
        y_center = self.cfg.fdtd_y_center_m
        self.session.addprofile()
        self.session.set('name', name)
        self.session.set('monitor type', '2D x-normal')
        self.session.set('x', self.cfg.x_span_m / 4.0)
        self.session.set('y', y_center)
        self.session.set('y span', self.cfg.mode_window.y_span_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.mode_window.z_span_m)
        self.session.set('override global monitor settings', 1)
        self.session.set('use wavelength spacing', 1)
        self.session.set('wavelength center', wavelength_m)
        self.session.set('wavelength span', 1e-08)

    def _add_spectrum_monitor(self, name: str='spdc_spectrum_monitor') -> None:
        y_center = self.cfg.fdtd_y_center_m
        self.session.addpower()
        self.session.set('name', name)
        self.session.set('monitor type', '2D x-normal')
        self.session.set('x', self.cfg.x_span_m / 2.0)
        self.session.set('y', y_center)
        self.session.set('y span', self.cfg.mode_window.y_span_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.mode_window.z_span_m)
        self.session.set('override global monitor settings', 1)
        self.session.set('use wavelength spacing', 1)
        self.session.set('wavelength center', self.cfg.spdc_spectrum.wavelength_center_m)
        self.session.set('wavelength span', self.cfg.spdc_spectrum.wavelength_span_m)
        self.session.set('frequency points', self.cfg.spdc_spectrum.num_points)
        for component in ('Ex', 'Ey', 'Ez'):
            self.session.set(f'output {component}', 1)

    def _add_sfg_monitors(self) -> None:
        y_center = self.cfg.fdtd_y_center_m
        self.session.addpower()
        self.session.set('name', self.cfg.sfg.monitor_name)
        self.session.set('monitor type', '2D x-normal')
        self.session.set('x', self.cfg.x_span_m / 2.0)
        self.session.set('y', y_center)
        self.session.set('y span', self.cfg.mode_window.y_span_m)
        self.session.set('z', 0.0)
        self.session.set('z span', self.cfg.mode_window.z_span_m)
        self.session.set('override global monitor settings', 1)
        self.session.set('use wavelength spacing', 1)
        self.session.set('wavelength center', self.cfg.sfg.pump_wavelength_m)
        self.session.set('wavelength span', self.cfg.sfg.signal_wavelength_stop_m - self.cfg.sfg.signal_wavelength_start_m)
        self.session.set('frequency points', self.cfg.sfg.num_signal_points)
        for component in ('Ex', 'Ey', 'Ez'):
            self.session.set(f'output {component}', 1)

    def _add_chi2_analysis_group(self) -> None:
        chi2_si = float(self.cfg.material.chi2_d11_pm_per_v) * 1e-12
        lsf = f'\ngroupscope("::model");\naddgroup;\nset("name", "shg_overlap_analysis");\nadduserprop("pump_wavelength_m", 2, {float(self.cfg.phase_matching.pump_wavelength_m):e});\nadduserprop("signal_wavelength_m", 2, {float(self.cfg.phase_matching.signal_wavelength_m):e});\nadduserprop("chi2_SI", 0, {chi2_si:e});\nadduserprop("interaction_length_m", 2, {float(self.cfg.core.interaction_length_m):e});\ngroupscope("::model");\n'
        self.session.eval(lsf)

    def _add_coincidence_analysis_group(self) -> None:
        chi2_si = float(self.cfg.material.chi2_d11_pm_per_v) * 1e-12
        lsf = f'\ngroupscope("::model");\naddgroup;\nset("name", "spdc_coincidence_analysis");\nadduserprop("pump_wavelength_m", 2, {float(self.cfg.phase_matching.pump_wavelength_m):e});\nadduserprop("signal_wavelength_m", 2, {float(self.cfg.phase_matching.signal_wavelength_m):e});\nadduserprop("idler_wavelength_m", 2, {float(self.cfg.phase_matching.signal_wavelength_m):e});\nadduserprop("chi2_SI", 0, {chi2_si:e});\nadduserprop("interaction_length_m", 2, {float(self.cfg.core.interaction_length_m):e});\nadduserprop("coincidence_window_ps", 0, {float(self.cfg.spdc_coincidence.coincidence_window_ps):e});\nadduserprop("detector_efficiency", 0, {float(self.cfg.spdc_coincidence.detector_efficiency):e});\nadduserprop("dark_count_rate_hz", 0, {float(self.cfg.spdc_coincidence.dark_count_rate_hz):e});\ngroupscope("::model");\n'
        self.session.eval(lsf)

    def build_waveguide(self, pump_mode_index: int=1, signal_mode_index: int=1) -> None:
        nk_table = load_nbocl2_nk_table(self.cfg.material.measured_index_file)
        lumapi = self._lumapi()
        self.session = lumapi.FDTD(hide=False)
        self.session.newproject()
        self.session.clear()
        self._add_substrate()
        self._register_material(nk_table)
        self._add_slab_layer()
        self._add_waveguide_core()
        self._add_fdtd_region()
        self._add_mesh_override()
        self._add_mode_source(source_name='signal_source_1550nm', wavelength_m=self.cfg.phase_matching.signal_wavelength_m, mode_index=signal_mode_index)
        self._add_mode_source(source_name='pump_source_775nm', wavelength_m=self.cfg.phase_matching.pump_wavelength_m, mode_index=pump_mode_index)
        self._add_field_monitor(name='cross_section_monitor')
        self._add_profile_monitor(self.cfg.phase_matching.pump_wavelength_m, 'profile_775nm')
        self._add_profile_monitor(self.cfg.phase_matching.signal_wavelength_m, 'profile_1550nm')
        self._add_spectrum_monitor(name='spdc_spectrum_monitor')
        self._add_sfg_monitors()
        self._add_chi2_analysis_group()
        self._add_coincidence_analysis_group()
        self.session.save(self.cfg.output_fsp)
        self.session.close()