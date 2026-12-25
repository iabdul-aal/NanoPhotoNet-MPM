from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np
_SELLMEIER = {'x': (4.52, 2.1, 0.088), 'y': (4.2, 1.85, 0.082), 'z': (4.35, 1.98, 0.085)}
PUMP_WAVELENGTH_UM = 0.775
SIGNAL_WAVELENGTH_UM = 1.55
C = 299792458.0

def resolve_material_file(index_file: str | Path) -> Path:
    path = Path(index_file).expanduser()
    module_dir = Path(__file__).resolve().parent
    repo_root = module_dir.parent
    for candidate in (path, Path.cwd() / path, module_dir / path.name, repo_root / path, repo_root / path.name):
        resolved = candidate.resolve()
        if resolved.exists():
            return resolved
    raise FileNotFoundError(f'Material index file not found: {index_file}')

def _read_nk_raw(index_file: str | Path, wavelength_min_nm: float, wavelength_max_nm: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    raw = np.loadtxt(resolve_material_file(index_file))
    mask = (raw[:, 0] >= wavelength_min_nm) & (raw[:, 0] <= wavelength_max_nm)
    return (raw[mask, 0], raw[mask, 1], raw[mask, 2])

def load_nbocl2_nk_table(index_file: str | Path, wavelength_min_nm: float=600.0, wavelength_max_nm: float=1700.0) -> np.ndarray:
    wl_nm, n, k = _read_nk_raw(index_file, wavelength_min_nm, wavelength_max_nm)
    wl_m = wl_nm * 1e-09
    freq = C / wl_m
    order = np.argsort(freq)
    eps = (n[order] + 1j * k[order]) ** 2
    return np.column_stack([freq[order], eps])

def load_nk_index_table(index_file: str | Path, wavelength_min_nm: float=600.0, wavelength_max_nm: float=1700.0) -> np.ndarray:
    wl_nm, n, k = _read_nk_raw(index_file, wavelength_min_nm, wavelength_max_nm)
    wl_m = wl_nm * 1e-09
    order = np.argsort(wl_m)
    return np.column_stack([wl_m[order], n[order], k[order]])

def refractive_index(wavelength_um: float, crystal_axis: str='x') -> float:
    a, b, c = _SELLMEIER[crystal_axis]
    n_sq = a + b / (1.0 - c / wavelength_um ** 2)
    return float(np.sqrt(np.maximum(n_sq, 1.0)))

def group_index(wavelength_um: float, crystal_axis: str='x') -> float:
    d = 1e-05
    dn_dl = (refractive_index(wavelength_um + d, crystal_axis) - refractive_index(wavelength_um - d, crystal_axis)) / (2.0 * d)
    return refractive_index(wavelength_um, crystal_axis) - wavelength_um * dn_dl

def phase_index_mismatch(pump_wavelength_um: float=PUMP_WAVELENGTH_UM, signal_wavelength_um: float=SIGNAL_WAVELENGTH_UM, crystal_axis: str='x') -> float:
    return refractive_index(pump_wavelength_um, crystal_axis) - refractive_index(signal_wavelength_um, crystal_axis)

def coherence_length_bulk(pump_wavelength_um: float=PUMP_WAVELENGTH_UM, signal_wavelength_um: float=SIGNAL_WAVELENGTH_UM, crystal_axis: str='x') -> float:
    delta_n = phase_index_mismatch(pump_wavelength_um, signal_wavelength_um, crystal_axis)
    if abs(delta_n) < 1e-12:
        return float('inf')
    delta_k = 2.0 * np.pi * delta_n / (pump_wavelength_um * 1e-06)
    return float(np.pi / abs(delta_k))

def group_velocity_mismatch(pump_wavelength_um: float=PUMP_WAVELENGTH_UM, signal_wavelength_um: float=SIGNAL_WAVELENGTH_UM, crystal_axis: str='x') -> float:
    return (group_index(pump_wavelength_um, crystal_axis) - group_index(signal_wavelength_um, crystal_axis)) / C

def chi2_tensor_lumerical(d11_pm_per_v: float=200.0) -> np.ndarray:
    return np.array([2.0 * d11_pm_per_v * 1e-12])

def gvd_coefficient(wavelength_um: float, crystal_axis: str='x') -> float:
    d = 0.0001
    ng_p = group_index(wavelength_um + d, crystal_axis)
    ng_m = group_index(wavelength_um - d, crystal_axis)
    d2n_dl2 = (ng_p - 2.0 * group_index(wavelength_um, crystal_axis) + ng_m) / d ** 2
    wl_m = wavelength_um * 1e-06
    return -wl_m ** 2 / (2.0 * np.pi * C) * d2n_dl2

def dispersion_reference_table(wavelengths_um: list[float] | None=None, crystal_axis: str='x') -> dict[float, dict[str, float]]:
    wavelengths = wavelengths_um or [0.775, 1.064, 1.31, 1.55, 1.7]
    return {wl: {'n': refractive_index(wl, crystal_axis), 'ng': group_index(wl, crystal_axis), 'gvd_fs2_per_mm': gvd_coefficient(wl, crystal_axis) * 1e+27} for wl in wavelengths}

def sellmeier_dispersion_array(wavelengths_nm: list[float], crystal_axis: str='x') -> np.ndarray:
    wls = np.asarray(wavelengths_nm, dtype=np.float64)
    n = np.array([refractive_index(w * 0.001, crystal_axis) for w in wls])
    ng = np.array([group_index(w * 0.001, crystal_axis) for w in wls])
    return np.column_stack([wls, n, ng])

@dataclass
class MaterialConfig:
    name: str = 'NbOCl2 MPM'
    measured_index_file: str = 'NbOCl2x-measured-index.txt'
    chi2_d11_pm_per_v: float = 200.0
    rgba_color: tuple[float, float, float, float] = (0.2, 0.6, 1.0, 1.0)

@dataclass
class CoreGeometryConfig:
    width_m: float = 8e-07
    height_m: float = 3e-07
    length_m: float = 1e-05
    interaction_length_m: float = 6e-05
    etch_fraction: float = 1.0

    @property
    def slab_thickness_m(self) -> float:
        return self.height_m * (1.0 - self.etch_fraction)

    @property
    def ridge_height_m(self) -> float:
        return self.height_m * self.etch_fraction

    @property
    def ridge_bottom_m(self) -> float:
        return self.slab_thickness_m

    @property
    def ridge_center_y_m(self) -> float:
        return self.ridge_bottom_m + self.ridge_height_m / 2.0

@dataclass
class SubstrateConfig:
    thickness_m: float = 2e-06
    material_name: str = 'SiO2 (Glass) - Palik'
    refractive_index: float = 1.44

@dataclass
class FdtdRegionConfig:
    x_span_m: float = 1e-05
    y_span_m: float = 5e-06
    z_span_m: float = 4e-06
    simulation_time_s: float = 2e-12
    background_index: float = 1.0
    mesh_accuracy: int = 4

@dataclass
class MeshOverrideConfig:
    resolution_m: float = 5e-09
    padding_m: float = 1.5e-07

@dataclass
class ModeSolverWindowConfig:
    y_span_m: float = 4e-06
    z_span_m: float = 4e-06
    num_trial_modes: int = 20
    min_te_fraction: float = 0.7

@dataclass
class PhaseMatchingConfig:
    pump_wavelength_m: float = 7.75e-07
    signal_wavelength_m: float = 1.55e-06
    pump_mode_index: int = 1
    signal_mode_index: int = 1

@dataclass
class AdcCouplerConfig:
    enabled: bool = False
    gap_m: float = 2e-07
    coupler_width_m: float = 4e-07
    coupler_length_m: float = 2e-05

@dataclass
class SpdcSpectrumConfig:
    wavelength_center_m: float = 1.55e-06
    wavelength_span_m: float = 2e-07
    num_points: int = 201
    gvd_fs2_per_mm: float | None = None

    @property
    def wavelength_min_m(self) -> float:
        return self.wavelength_center_m - self.wavelength_span_m / 2.0

    @property
    def wavelength_max_m(self) -> float:
        return self.wavelength_center_m + self.wavelength_span_m / 2.0

@dataclass
class SpdcCoincidenceConfig:
    pump_power_levels_mw: list[float] = field(default_factory=lambda: [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0])
    detector_efficiency: float = 0.85
    dark_count_rate_hz: float = 100.0
    coincidence_window_ps: float = 100.0
    herald_filter_bandwidth_nm: float = 1.0
    signal_filter_bandwidth_nm: float = 1.0
    num_time_bins: int = 201
    time_bin_width_ps: float = 10.0

@dataclass
class SfgPhaseMatchingConfig:
    signal_wavelength_start_m: float = 1.48e-06
    signal_wavelength_stop_m: float = 1.63e-06
    num_signal_points: int = 51
    pump_wavelength_m: float = 7.75e-07
    monitor_name: str = 'sfg_phase_matching'

@dataclass
class ModeConverterConfig:
    enabled: bool = False
    input_width_m: float = 4e-07
    output_width_m: float = 8e-07
    converter_length_m: float = 3e-05
    gap_m: float = 1.5e-07
    monitor_conversion_efficiency: bool = True
    num_wavelength_points: int = 51

@dataclass
class OutputConfig:
    base_dir: str = 'results/fdtd'
    save_spdc_spectrum: bool = True
    save_car_pgr: bool = True
    save_g2_heralded: bool = True
    save_sfg_phase_matching: bool = True
    save_mode_profiles: bool = True
    save_field_monitors: bool = True
    save_chi2_analysis: bool = True
    mat_prefix: str = 'NbOCl2_MPM'

@dataclass
class WaveguideSimulationConfig:
    material: MaterialConfig = field(default_factory=MaterialConfig)
    core: CoreGeometryConfig = field(default_factory=CoreGeometryConfig)
    substrate: SubstrateConfig = field(default_factory=SubstrateConfig)
    fdtd: FdtdRegionConfig = field(default_factory=FdtdRegionConfig)
    mesh: MeshOverrideConfig = field(default_factory=MeshOverrideConfig)
    mode_window: ModeSolverWindowConfig = field(default_factory=ModeSolverWindowConfig)
    phase_matching: PhaseMatchingConfig = field(default_factory=PhaseMatchingConfig)
    adc: AdcCouplerConfig = field(default_factory=AdcCouplerConfig)
    spdc_spectrum: SpdcSpectrumConfig = field(default_factory=SpdcSpectrumConfig)
    spdc_coincidence: SpdcCoincidenceConfig = field(default_factory=SpdcCoincidenceConfig)
    sfg: SfgPhaseMatchingConfig = field(default_factory=SfgPhaseMatchingConfig)
    mode_converter: ModeConverterConfig = field(default_factory=ModeConverterConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    output_fsp: str = 'simulation/projects/NbOCl2_MPM_waveguide.fsp'

    @property
    def x_span_m(self) -> float:
        return self.fdtd.x_span_m

    @x_span_m.setter
    def x_span_m(self, value: float) -> None:
        self.fdtd.x_span_m = value
        self.core.length_m = value

    @property
    def fdtd_y_center_m(self) -> float:
        return self.core.ridge_center_y_m

    @property
    def substrate_fdtd_bottom_m(self) -> float:
        return self.fdtd_y_center_m - self.fdtd.y_span_m / 2.0

@dataclass
class DimensionSweepConfig:
    widths_nm: list[int] = field(default_factory=lambda: list(range(100, 1100, 100)))
    heights_nm: list[int] = field(default_factory=lambda: list(range(100, 1100, 100)))
    wavelengths_nm: list[int] = field(default_factory=lambda: [775, 1550])
    num_modes: int = 6
    profiles_dir: str = 'data/profiles'
    sweep_project_file: str = 'simulation/projects/NbOCl2_MPM_Sweep.lms'
    min_te_fraction: float = 0.7