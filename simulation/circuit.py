from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from simulation.metrics import effective_refractive_index

class CircuitTestbench:

    def __init__(self, width_nm: int, height_nm: int, pump_wavelength_nm: int=775, signal_wavelength_nm: int=1550, length_m: float=6e-05, loss_db_per_cm: float=1.0):
        self.width_nm = width_nm
        self.height_nm = height_nm
        self.pump_wavelength_nm = pump_wavelength_nm
        self.signal_wavelength_nm = signal_wavelength_nm
        self.length_m = length_m
        self.loss_m = loss_db_per_cm * 100.0 * np.log(10) / 10.0

    def generate_jsa(self, num_points: int=101, span_nm: float=100.0) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        c = 299792458.0
        center_s = self.signal_wavelength_nm * 1e-09
        center_i = self.signal_wavelength_nm * 1e-09
        wls = np.linspace(center_s - span_nm * 1e-09 / 2.0, center_s + span_nm * 1e-09 / 2.0, num_points)
        wli = np.linspace(center_i - span_nm * 1e-09 / 2.0, center_i + span_nm * 1e-09 / 2.0, num_points)
        ws = 2.0 * np.pi * c / wls
        wi = 2.0 * np.pi * c / wli
        w_grid_s, w_grid_i = np.meshgrid(ws, wi, indexing='ij')
        wp = w_grid_s + w_grid_i
        wp_center = 2.0 * np.pi * c / (self.pump_wavelength_nm * 1e-09)
        sigma_p = 2.0 * np.pi * c / (self.pump_wavelength_nm ** 2 * 1e-09) * 1e-09
        pump_env = np.exp(-0.5 * ((wp - wp_center) / sigma_p) ** 2)
        try:
            neff_s = np.array([effective_refractive_index(self.width_nm, self.height_nm, int(w * 1000000000.0)).real for w in wls])
            neff_p = effective_refractive_index(self.width_nm, self.height_nm, self.pump_wavelength_nm).real
        except Exception:
            from simulation.waveguide_config import refractive_index
            neff_s = np.array([refractive_index(w * 1000000.0, 'x') for w in wls])
            neff_p = refractive_index(self.pump_wavelength_nm * 0.001, 'x')
        neff_grid_s, neff_grid_i = np.meshgrid(neff_s, neff_s, indexing='ij')
        beta_s = w_grid_s * neff_grid_s / c
        beta_i = w_grid_i * neff_grid_i / c
        beta_p = wp * neff_p / c
        dk = beta_p - beta_s - beta_i
        pmf = np.sinc(dk * self.length_m / (2.0 * np.pi)) * np.exp(1j * dk * self.length_m / 2.0)
        jsa = pump_env * pmf
        return (jsa, wls, wli)

    def apply_waveguide(self, jsa: np.ndarray, length_m: float) -> np.ndarray:
        return jsa * np.exp(-self.loss_m * length_m)

    def apply_beamsplitter(self, jsa1: np.ndarray, jsa2: np.ndarray, transmission: float) -> tuple[np.ndarray, np.ndarray]:
        t = np.sqrt(transmission)
        r = np.sqrt(1.0 - transmission)
        out1 = t * jsa1 + 1j * r * jsa2
        out2 = 1j * r * jsa1 + t * jsa2
        return (out1, out2)

    def apply_filter(self, jsa: np.ndarray, wls: np.ndarray, wli: np.ndarray, bandwidth_nm: float) -> np.ndarray:
        center_s = self.signal_wavelength_nm * 1e-09
        center_i = self.signal_wavelength_nm * 1e-09
        sigma_f = bandwidth_nm * 1e-09
        filter_s = np.exp(-0.5 * ((wls - center_s) / sigma_f) ** 2)
        filter_i = np.exp(-0.5 * ((wli - center_i) / sigma_f) ** 2)
        f_grid_s, f_grid_i = np.meshgrid(filter_s, filter_i, indexing='ij')
        return jsa * f_grid_s * f_grid_i

    def compute_metrics(self, jsa: np.ndarray, wls: np.ndarray, wli: np.ndarray, detector_efficiency: float=0.85, dark_count_rate_hz: float=100.0, coincidence_window_ps: float=100.0) -> dict[str, float]:
        dw_s = np.abs(wls[1] - wls[0]) if len(wls) > 1 else 1.0
        dw_i = np.abs(wli[1] - wli[0]) if len(wli) > 1 else 1.0
        jsa_sq = np.abs(jsa) ** 2
        pgr = float(np.sum(jsa_sq) * dw_s * dw_i)
        pgr_scaled = pgr * 1e+31
        eta = detector_efficiency
        tau = coincidence_window_ps * 1e-12
        coin = eta ** 2 * pgr_scaled
        singles_s = eta * pgr_scaled + dark_count_rate_hz
        singles_i = eta * pgr_scaled + dark_count_rate_hz
        acc = singles_s * singles_i * tau
        car = coin / acc if acc > 0 else float('inf')
        g2 = 1.0 / pgr_scaled if pgr_scaled > 0 else float('inf')
        heralding = coin / singles_i if singles_i > 0 else 0.0
        return {'pair_generation_rate': pgr_scaled, 'coincidences': coin, 'car': car, 'g2_zero': g2, 'heralding_efficiency': heralding}