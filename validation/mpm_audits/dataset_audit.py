from __future__ import annotations
import json
import warnings
from pathlib import Path
from typing import Any
import numpy as np
from src.data_layout import assign_mode_labels, get_paths, resolve_profile_path, _parse_profile_name
from src.dataset import load_mat
_N_SUBSTRATE_DEFAULT = 1.4657

def audit_dataset(data_dir: str | Path, *, num_modes: int=6, te_threshold: float=0.5, n_substrate: float=_N_SUBSTRATE_DEFAULT, check_field_arrays: bool = False) -> dict[str, Any]:
    data_path = Path(data_dir).expanduser().resolve()
    paths = get_paths(data_path)
    geometries: dict[tuple[int, int], dict[str, Any]] = {}
    violations: list[dict[str, Any]] = []
    total_profiles = 0
    for w, h, gdir in paths.iter_geometry_dirs():
        key = (w, h)
        if key not in geometries:
            geometries[key] = {'width_nm': w, 'height_nm': h, 'modes_775': {}, 'modes_1550': {}}
        for f in sorted(gdir.glob('profile_*.mat')):
            parsed = _parse_profile_name(f.name)
            if parsed is None:
                continue
            pw, ph, wl, mode = parsed
            total_profiles += 1
            try:
                mat = load_mat(f)
            except Exception as exc:
                violations.append({'type': 'load_error', 'file': str(f), 'error': str(exc)})
                continue
            neff_raw = mat.get('neff')
            if neff_raw is None:
                violations.append({'type': 'missing_neff', 'file': str(f)})
                continue
            neff = float(np.real(np.asarray(neff_raw).reshape(-1)[0]))
            te_raw = mat.get('te_fraction')
            te = float(np.asarray(te_raw, dtype=np.float64).reshape(-1)[0]) if te_raw is not None else float('nan')
            ng_raw = mat.get('ng', mat.get('ng_val'))
            ng = float(np.asarray(ng_raw, dtype=np.float64).reshape(-1)[0]) if ng_raw is not None else 0.0
            entry_valid = True
            if not np.isfinite(neff):
                violations.append({'type': 'non_finite_neff', 'file': str(f), 'neff': neff})
                entry_valid = False
            if np.isfinite(neff) and neff <= n_substrate:
                violations.append({'type': 'neff_below_substrate', 'file': str(f), 'neff': neff, 'n_substrate': n_substrate})
                entry_valid = False
            if te_raw is not None and (not np.isfinite(te) or te < 0.0 or te > 1.0):
                violations.append({'type': 'invalid_te_fraction', 'file': str(f), 'te_fraction': te})
            has_field = any((k in mat for k in ('Emag', 'Ex', 'Ey', 'Ez')))
            if not has_field:
                violations.append({'type': 'no_field_data', 'file': str(f)})
                entry_valid = False
            if has_field and check_field_arrays:
                try:
                    field = mat.get('Emag')
                    if field is None:
                        for comp in ('Ex', 'Ey', 'Ez'):
                            if comp in mat:
                                field = np.abs(np.asarray(mat[comp]))
                                break
                    field = np.asarray(field, dtype=np.float64)
                    if not np.isfinite(field).all():
                        violations.append({'type': 'non_finite_field', 'file': str(f)})
                        entry_valid = False
                    elif np.abs(field).max() == 0.0:
                        violations.append({'type': 'zero_field', 'file': str(f)})
                        entry_valid = False
                except Exception as exc:
                    violations.append({'type': 'field_read_error', 'file': str(f), 'error': str(exc)})
            wl_key = f'modes_{wl}'
            if wl_key in geometries[key]:
                geometries[key][wl_key][mode] = {'neff': neff, 'ng': ng, 'te_fraction': te, 'valid': entry_valid, 'te_label': 'TE' if np.isfinite(te) and te >= te_threshold else 'TM'}
    n_geom = len(geometries)
    both_wl = 0
    pump_only = 0
    signal_only = 0
    neither = 0
    total_te_775 = 0
    total_tm_775 = 0
    total_te_1550 = 0
    total_tm_1550 = 0
    modes_per_geom_775: list[int] = []
    modes_per_geom_1550: list[int] = []
    per_geometry: list[dict[str, Any]] = []
    for (w, h), info in sorted(geometries.items()):
        valid_775 = {m: d for m, d in info['modes_775'].items() if d['valid']}
        valid_1550 = {m: d for m, d in info['modes_1550'].items() if d['valid']}
        n775 = len(valid_775)
        n1550 = len(valid_1550)
        has_775 = n775 > 0
        has_1550 = n1550 > 0
        modes_per_geom_775.append(n775)
        modes_per_geom_1550.append(n1550)
        if has_775 and has_1550:
            both_wl += 1
        elif has_775:
            pump_only += 1
        elif has_1550:
            signal_only += 1
        else:
            neither += 1
        for d in valid_775.values():
            if d['te_label'] == 'TE':
                total_te_775 += 1
            else:
                total_tm_775 += 1
        for d in valid_1550.values():
            if d['te_label'] == 'TE':
                total_te_1550 += 1
            else:
                total_tm_1550 += 1
        per_geometry.append({'width_nm': w, 'height_nm': h, 'n_modes_775': n775, 'n_modes_1550': n1550, 'valid_spdc': has_775 and has_1550, 'n_valid_pairs': n775 * n1550 if has_775 and has_1550 else 0, 'modes_775': {str(m): d for m, d in sorted(valid_775.items())}, 'modes_1550': {str(m): d for m, d in sorted(valid_1550.items())}})
    total_valid_pairs = sum((g['n_valid_pairs'] for g in per_geometry))
    report = {'data_dir': str(data_path), 'total_profiles': total_profiles, 'geometry_count': n_geom, 'sparsity': {'both_wavelengths': both_wl, 'pump_only_775nm': pump_only, 'signal_only_1550nm': signal_only, 'neither': neither, 'total_valid_spdc_pairs': total_valid_pairs}, 'wavelength_stats': {'775nm': {'total_valid_modes': sum(modes_per_geom_775), 'modes_per_geometry_min': min(modes_per_geom_775) if modes_per_geom_775 else 0, 'modes_per_geometry_max': max(modes_per_geom_775) if modes_per_geom_775 else 0, 'modes_per_geometry_mean': float(np.mean(modes_per_geom_775)) if modes_per_geom_775 else 0.0}, '1550nm': {'total_valid_modes': sum(modes_per_geom_1550), 'modes_per_geometry_min': min(modes_per_geom_1550) if modes_per_geom_1550 else 0, 'modes_per_geometry_max': max(modes_per_geom_1550) if modes_per_geom_1550 else 0, 'modes_per_geometry_mean': float(np.mean(modes_per_geom_1550)) if modes_per_geom_1550 else 0.0}}, 'te_tm_distribution': {'te_modes_775nm': total_te_775, 'tm_modes_775nm': total_tm_775, 'te_modes_1550nm': total_te_1550, 'tm_modes_1550nm': total_tm_1550}, 'physics_violations': violations, 'physics_violation_count': len(violations), 'profiles_per_geometry': per_geometry}
    return report

def save_audit_report(report: dict[str, Any], output_path: str | Path) -> Path:
    out = Path(output_path).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)

    def _convert(obj: Any) -> Any:
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return obj
    out.write_text(json.dumps(report, indent=2, default=_convert), encoding='utf-8')
    return out

def print_audit_summary(report: dict[str, Any]) -> None:
    sp = report['sparsity']
    wl = report['wavelength_stats']
    te = report['te_tm_distribution']
    print('=' * 60)
    print('NanoPhotoNet-MPM Dataset Audit')
    print('=' * 60)
    print(f"Data directory: {report['data_dir']}")
    print(f"Total profiles: {report['total_profiles']}")
    print(f"Geometry configs: {report['geometry_count']}")
    print()
    print('Modal availability:')
    print(f"  Both wavelengths: {sp['both_wavelengths']}")
    print(f"  775 nm only:      {sp['pump_only_775nm']}")
    print(f"  1550 nm only:     {sp['signal_only_1550nm']}")
    print(f"  Neither:          {sp['neither']}")
    print(f"  Valid SPDC pairs: {sp['total_valid_spdc_pairs']}")
    print()
    print('775 nm modes:')
    s775 = wl['775nm']
    print(f"  Total: {s775['total_valid_modes']}  Per-geom: min={s775['modes_per_geometry_min']} max={s775['modes_per_geometry_max']} mean={s775['modes_per_geometry_mean']:.1f}")
    print('1550 nm modes:')
    s1550 = wl['1550nm']
    print(f"  Total: {s1550['total_valid_modes']}  Per-geom: min={s1550['modes_per_geometry_min']} max={s1550['modes_per_geometry_max']} mean={s1550['modes_per_geometry_mean']:.1f}")
    print()
    print('TE/TM distribution:')
    print(f"  775 nm: TE={te['te_modes_775nm']} TM={te['tm_modes_775nm']}")
    print(f"  1550 nm: TE={te['te_modes_1550nm']} TM={te['tm_modes_1550nm']}")
    print()
    nv = report['physics_violation_count']
    if nv > 0:
        print(f'WARNING: Physics violations: {nv}')
        from collections import Counter
        types = Counter((v['type'] for v in report['physics_violations']))
        for t, c in types.most_common():
            print(f'  {t}: {c}')
    else:
        print('SUCCESS: No physics violations found')
    print('=' * 60)