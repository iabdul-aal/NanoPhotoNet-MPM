"""Compatibility helpers for integrated NanoPhotoNet-MPM simulation & audit utilities.

Provides the small subset of helpers previously located under ``src.*`` so that
``simulation/fde_solver.py``, ``simulation/metrics.py``, and
``validation/mpm_audits/*.py`` import and execute cleanly against the unified
repository layout.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator

import h5py
import numpy as np
import scipy.constants
import scipy.io

C0: float = float(scipy.constants.c)

_PROFILE_RE = re.compile(
    r"^profile_w(\d+)nm_h(\d+)nm_wl(\d+)nm_m(\d+)\.mat$",
    re.IGNORECASE,
)
_GEOM_DIR_RE = re.compile(r"^w(\d+)nm_h(\d+)nm$", re.IGNORECASE)


def _parse_profile_name(filename: str) -> tuple[int, int, int, int] | None:
    """Parse ``profile_w<W>nm_h<H>nm_wl<WL>nm_m<M>.mat`` into integer tuples."""
    m = _PROFILE_RE.match(Path(filename).name)
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3)), int(m.group(4))


def canonical_profile_relpath(
    width_nm: int, height_nm: int, wavelength_nm: int, mode_index: int
) -> Path:
    """Return canonical relative path under ``data/`` for a mode profile."""
    return (
        Path("profiles")
        / f"w{int(width_nm)}nm_h{int(height_nm)}nm"
        / f"profile_w{int(width_nm)}nm_h{int(height_nm)}nm_wl{int(wavelength_nm)}nm_m{int(mode_index)}.mat"
    )


def resolve_profile_path(
    data_dir: str | Path,
    width_nm: int,
    height_nm: int,
    wavelength_nm: int,
    mode_index: int,
) -> Path | None:
    """Locate a mode profile `.mat` file inside ``data_dir`` if it exists."""
    base = Path(data_dir).expanduser().resolve()
    rel = canonical_profile_relpath(width_nm, height_nm, wavelength_nm, mode_index)
    for candidate in (base / rel, base / rel.name):
        if candidate.exists():
            return candidate
    return None


@dataclass(frozen=True)
class DataPaths:
    data_dir: Path

    @property
    def profiles_dir(self) -> Path:
        return self.data_dir / "profiles"

    def iter_geometry_dirs(self) -> Iterator[tuple[int, int, Path]]:
        if not self.profiles_dir.exists():
            return
        for d in sorted(self.profiles_dir.iterdir()):
            if not d.is_dir():
                continue
            m = _GEOM_DIR_RE.match(d.name)
            if m:
                yield int(m.group(1)), int(m.group(2)), d


def get_paths(data_dir: str | Path) -> DataPaths:
    return DataPaths(data_dir=Path(data_dir).expanduser().resolve())


def load_mat(path: str | Path) -> dict[str, Any]:
    """Load MATLAB v5 or v7.3 (HDF5) ``.mat`` file into a flat dictionary."""
    fp = Path(path)
    try:
        return scipy.io.loadmat(str(fp), squeeze_me=True)
    except NotImplementedError:
        out: dict[str, Any] = {}
        with h5py.File(str(fp), "r") as fh:
            def _visitor(name: str, node: Any) -> None:
                if isinstance(node, h5py.Dataset):
                    out[name.replace("/", ".")] = np.array(node)
            fh.visititems(_visitor)
        return out


def assign_mode_labels(
    modes: dict[int, dict[str, Any]],
    *,
    te_threshold: float = 0.5,
) -> dict[int, str]:
    """Assign TE/TM mode order labels sorted by descending effective index."""
    ordered = sorted(
        modes.items(),
        key=lambda kv: float(np.real(kv[1].get("neff", 0.0))),
        reverse=True,
    )
    te_idx = 0
    tm_idx = 0
    labels: dict[int, str] = {}
    for mode_num, info in ordered:
        te_frac = float(info.get("te_fraction", float("nan")))
        if np.isnan(te_frac) or te_frac >= te_threshold:
            labels[mode_num] = f"TE{te_idx}0"
            te_idx += 1
        else:
            labels[mode_num] = f"TM{tm_idx}0"
            tm_idx += 1
    return labels


class WaveguideDataset:
    """Minimal fallback wrapper pointing to ``training.dataset`` when available."""

    def __init__(self, data_dir: str | Path) -> None:
        self.data_dir = Path(data_dir).expanduser().resolve()
        self.paths = get_paths(self.data_dir)
