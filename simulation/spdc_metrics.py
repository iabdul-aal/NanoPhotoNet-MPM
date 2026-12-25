from __future__ import annotations
import sys
from pathlib import Path
from typing import Any
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from simulation.waveguide_config import PhaseMatchingConfig, gvd_coefficient
from simulation.metrics import C, HBAR, load_mode_profile, phase_mismatch, nonlinear_mode_overlap, normalized_conversion_efficiency, effective_refractive_index, propagation_constant, group_velocity_mismatch, effective_mode_area, _real_scalar

def spdc_pair_rate(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, pump_power_w: float=0.0001, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, profiles_dir: str | Path='data/profiles') -> float:
    eta_norm = normalized_conversion_efficiency(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, pump_mode_index, signal_mode_index, signal_mode_index, interaction_length_m, chi2_pm_per_v, profiles_dir)
    omega_pump = 2.0 * np.pi * C / (pump_wavelength_nm * 1e-09)
    pair_rate = eta_norm * interaction_length_m ** 2 * pump_power_w * omega_pump / HBAR
    return float(pair_rate)

def find_mpm_mode_index(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, max_pump_modes: int=6, min_te_fraction: float=0.7, profiles_dir: str | Path='data/profiles') -> tuple[int, float]:
    best_mode = 1
    best_dk = float('inf')
    for m in range(1, max_pump_modes + 1):
        try:
            prof = load_mode_profile(width_nm, height_nm, pump_wavelength_nm, m, profiles_dir)
        except FileNotFoundError:
            continue
        te_frac = _real_scalar(prof, 'te_fraction', default=1.0)
        if te_frac < min_te_fraction:
            continue
        dk = abs(phase_mismatch(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, signal_wavelength_nm, m, 1, 1, profiles_dir))
        if dk < best_dk:
            best_dk = dk
            best_mode = m
    return (best_mode, best_dk)

def spdc_spectrum(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, wavelength_span_m: float=2e-07, num_points: int=201, profiles_dir: str | Path='data/profiles') -> dict[str, np.ndarray]:
    center_wl = signal_wavelength_nm * 1e-09
    wavelengths = np.linspace(center_wl - wavelength_span_m / 2.0, center_wl + wavelength_span_m / 2.0, num_points)
    pump_wavelength_m = pump_wavelength_nm * 1e-09
    try:
        gvd_s2_per_m = float(gvd_coefficient(signal_wavelength_nm * 0.001))
    except Exception:
        gvd_s2_per_m = -1e-25
    detuning = 1.0 / wavelengths - 1.0 / (2.0 * pump_wavelength_m)
    arg = 2.0 * np.pi ** 2 * C ** 2 * interaction_length_m * gvd_s2_per_m * detuning ** 2
    spectrum = np.sinc(arg / np.pi) ** 2
    peak = float(np.max(spectrum))
    if peak > 0.0:
        spectrum = spectrum / peak
    return {'wavelengths_m': wavelengths, 'spectrum': spectrum.astype(np.float64), 'wavelengths_nm': wavelengths * 1000000000.0, 'gvd_s2_per_m': np.asarray([gvd_s2_per_m], dtype=np.float64)}

def pair_generation_rate(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, pump_power_w: float=0.001, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, profiles_dir: str | Path='data/profiles') -> float:
    return spdc_pair_rate(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, pump_mode_index, signal_mode_index, pump_power_w, interaction_length_m, chi2_pm_per_v, profiles_dir)

def coincidence_to_accidental_ratio(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, pump_power_w: float=0.001, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, detector_efficiency: float=0.85, dark_count_rate_hz: float=100.0, coincidence_window_ps: float=100.0, profiles_dir: str | Path='data/profiles') -> float:
    pgr = pair_generation_rate(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, pump_mode_index, signal_mode_index, pump_power_w, interaction_length_m, chi2_pm_per_v, profiles_dir)
    eta = detector_efficiency
    tau = coincidence_window_ps * 1e-12
    r_acc = dark_count_rate_hz ** 2 * tau
    r_coin = eta ** 2 * pgr
    if r_acc < 1e-30:
        return float('inf')
    return float(r_coin / r_acc)

def g2_zero_heralded(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, pump_power_w: float=0.001, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, profiles_dir: str | Path='data/profiles') -> float:
    pgr = pair_generation_rate(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, pump_mode_index, signal_mode_index, pump_power_w, interaction_length_m, chi2_pm_per_v, profiles_dir)
    if pgr < 1e-30:
        return float('inf')
    return float(1.0 / pgr)

def heralding_efficiency(width_nm: int, height_nm: int, pump_wavelength_nm: int, signal_wavelength_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, pump_power_w: float=0.001, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, detector_efficiency: float=0.85, filter_bandwidth_nm: float=1.0, profiles_dir: str | Path='data/profiles') -> float:
    eta = detector_efficiency
    spec = spdc_spectrum(width_nm, height_nm, pump_wavelength_nm, signal_wavelength_nm, pump_mode_index, signal_mode_index, interaction_length_m, chi2_pm_per_v, filter_bandwidth_nm * 1e-09, 51, profiles_dir)
    spectrum = spec['spectrum']
    if np.sum(spectrum) < 1e-30:
        return 0.0
    spectral_eff = float(np.max(spectrum) / np.sum(spectrum))
    return eta * spectral_eff

def extract_mpm_metrics(width_nm: int, height_nm: int, pump_mode_index: int=1, signal_mode_index: int=1, idler_mode_index: int | None=None, phase_matching_cfg: PhaseMatchingConfig | None=None, interaction_length_m: float=6e-05, chi2_pm_per_v: float=200.0, profiles_dir: str | Path='data/profiles', auto_find_pump_mode: bool=True) -> dict[str, float | int]:
    cfg = phase_matching_cfg or PhaseMatchingConfig()
    pump_wl_nm = round(cfg.pump_wavelength_m * 1000000000.0)
    signal_wl_nm = round(cfg.signal_wavelength_m * 1000000000.0)
    idler_mode_index = signal_mode_index if idler_mode_index is None else idler_mode_index
    if auto_find_pump_mode:
        pump_mode_index, _ = find_mpm_mode_index(width_nm, height_nm, pump_wl_nm, signal_wl_nm, profiles_dir=profiles_dir)
    delta_k = phase_mismatch(width_nm, height_nm, pump_wl_nm, signal_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, idler_mode_index, profiles_dir)
    gamma = nonlinear_mode_overlap(width_nm, height_nm, pump_wl_nm, signal_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, idler_mode_index, profiles_dir)
    eta_norm = normalized_conversion_efficiency(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, idler_mode_index, interaction_length_m, chi2_pm_per_v, profiles_dir)
    pair_rate = spdc_pair_rate(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, pump_power_w=0.0001, interaction_length_m=interaction_length_m, chi2_pm_per_v=chi2_pm_per_v, profiles_dir=profiles_dir)
    spec = spdc_spectrum(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, interaction_length_m, chi2_pm_per_v, profiles_dir=profiles_dir)
    car = coincidence_to_accidental_ratio(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, pump_power_w=0.001, interaction_length_m=interaction_length_m, chi2_pm_per_v=chi2_pm_per_v, profiles_dir=profiles_dir)
    g2 = g2_zero_heralded(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, pump_power_w=0.001, interaction_length_m=interaction_length_m, chi2_pm_per_v=chi2_pm_per_v, profiles_dir=profiles_dir)
    herald = heralding_efficiency(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, pump_power_w=0.001, interaction_length_m=interaction_length_m, chi2_pm_per_v=chi2_pm_per_v, profiles_dir=profiles_dir)
    return {'width_nm': width_nm, 'height_nm': height_nm, 'pump_mode_index': pump_mode_index, 'signal_mode_index': signal_mode_index, 'idler_mode_index': idler_mode_index, 'neff_pump': effective_refractive_index(width_nm, height_nm, pump_wl_nm, pump_mode_index, profiles_dir).real, 'neff_signal': effective_refractive_index(width_nm, height_nm, signal_wl_nm, signal_mode_index, profiles_dir).real, 'neff_idler': effective_refractive_index(width_nm, height_nm, signal_wl_nm, idler_mode_index, profiles_dir).real, 'beta_pump_rad_per_m': propagation_constant(width_nm, height_nm, pump_wl_nm, pump_mode_index, profiles_dir), 'beta_signal_rad_per_m': propagation_constant(width_nm, height_nm, signal_wl_nm, signal_mode_index, profiles_dir), 'beta_idler_rad_per_m': propagation_constant(width_nm, height_nm, signal_wl_nm, idler_mode_index, profiles_dir), 'phase_mismatch_rad_per_m': delta_k, 'coherence_length_m': float(np.pi / max(abs(delta_k), 1e-30)), 'group_velocity_mismatch_s_per_m': group_velocity_mismatch(width_nm, height_nm, pump_wl_nm, signal_wl_nm, pump_mode_index, signal_mode_index, profiles_dir), 'nonlinear_overlap': gamma, 'effective_area_pump_m2': effective_mode_area(width_nm, height_nm, pump_wl_nm, pump_mode_index, profiles_dir), 'effective_area_signal_m2': effective_mode_area(width_nm, height_nm, signal_wl_nm, signal_mode_index, profiles_dir), 'normalized_efficiency_per_W_per_m2': eta_norm, 'spdc_pair_rate_per_s_per_mW': pair_rate / 0.001, 'spdc_spectrum_peak_wavelength_nm': float(np.mean(spec['wavelengths_nm'])), 'spdc_spectrum_fwhm_nm': float(np.ptp(spec['wavelengths_nm']) * 0.5), 'coincidence_to_accidental_ratio': car, 'g2_zero_heralded': g2, 'heralding_efficiency': herald}