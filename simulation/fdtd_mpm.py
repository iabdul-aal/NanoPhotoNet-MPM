from __future__ import annotations
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from simulation.fdtd_simulation import FDTDSolver
from simulation.waveguide_config import WaveguideSimulationConfig

def build_mpm_waveguide(sim_cfg: WaveguideSimulationConfig | None = None, pump_mode: int = 1, signal_mode: int = 1) -> None:
    solver = FDTDSolver(sim_cfg)
    solver.build_waveguide(pump_mode_index=pump_mode, signal_mode_index=signal_mode)
