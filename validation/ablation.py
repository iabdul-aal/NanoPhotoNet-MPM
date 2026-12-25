# Copyright (c) 2026 Islam I. Abdulaal (Alexandria University) and
# Omar A. M. Abdelraouf (IMRE, A*STAR). All rights reserved.
# Licensed under the MIT License.
"""
ablation.py
===========
Plain MLP ablation of EigenmodeDeepONet for the NanoPhotoNet-MPM transverse
eigenmode solver (Stage 1).

EigenmodeDeepONetMLP replaces the Branch x Trunk operator-learning structure
with a direct MLP that concatenates geometry features (broadcast over spatial
points) with spatial coordinates. The n_eff head is geometry-only (no
coordinate dependence), matching the physics: the effective index is a global
waveguide property, not a per-point quantity.

Architecture
------------
  geom_encoder   : [5  -> 256 -> 256 -> 256]   3 x MLPBlock (LayerNorm + GELU)
  neff_head      : [256 -> 64 -> 1]             geometry-only n_eff prediction
  field_mlp      : [258 -> 256 -> 256 -> 256]   3 x MLPBlock + Linear(256, 6)
  output         : tanh(field_mlp) -> [B, 6, N]; neff_head -> [B, 1]

Approx parameter count: ~353 K
  (vs. EigenmodeDeepONet ~580 K — reported explicitly in ablation table)

Interface
---------
forward(p, r) -> (field_profile [B, 6, N], n_ef [B, 1])
  p : geometry  [B, 5]   = (w/1000, h/1000, wl/775, pol_flag, 1.0)
  r : coords    [B, N, 2] or [N, 2]  — same spatial grid as dataset
"""

from __future__ import annotations

import sys
from pathlib import Path

import torch
import torch.nn as nn

# Allow importing MLPBlock from training/models.py without changing cwd
_TRAINING_DIR = Path(__file__).resolve().parents[1] / "training"
if str(_TRAINING_DIR) not in sys.path:
    sys.path.insert(0, str(_TRAINING_DIR))

from models import MLPBlock  # LayerNorm + GELU block, identical to DeepONet


class EigenmodeDeepONetMLP(nn.Module):
    """
    Plain MLP ablation of EigenmodeDeepONet.

    Removes the factored Branch x Trunk operator-learning structure. Instead,
    geometry features are computed once per sample and broadcast to all spatial
    evaluation points, where they are concatenated with (normalised) coordinates
    before a shared MLP decodes the 6-component field vector.

    This isolates the contribution of the operator-learning inductive bias:
    if DeepONet outperforms this model under identical training conditions,
    the improvement is attributable to the Branch x Trunk factorisation.

    Parameters
    ----------
    geom_dim   : int, default 5   — geometry input dimension
    coord_dim  : int, default 2   — spatial coordinate dimension  
    hidden_dim : int, default 256 — MLP width (matches BranchNet/TrunkNet)
    """

    def __init__(
        self,
        geom_dim: int = 5,
        coord_dim: int = 2,
        hidden_dim: int = 256,
    ) -> None:
        super().__init__()

        # ── Geometry encoder ─────────────────────────────────────────────────
        # Mirrors the depth of BranchNet.mlp (3 MLPBlocks)
        self.geom_encoder = nn.Sequential(
            MLPBlock(geom_dim, hidden_dim),
            MLPBlock(hidden_dim, hidden_dim),
            MLPBlock(hidden_dim, hidden_dim),
        )

        # ── n_eff head (geometry only) ────────────────────────────────────────
        # Identical topology to BranchNet.index_head
        self.neff_head = nn.Sequential(
            nn.Linear(hidden_dim, 64),
            nn.LayerNorm(64),
            nn.GELU(),
            nn.Linear(64, 1),
        )

        # ── Field MLP (geom features + coordinates) ───────────────────────────
        # Mirrors TrunkNet.mlp depth (3 MLPBlocks) feeding into a linear head.
        # Input dim = hidden_dim + coord_dim (geom broadcast || coords)
        self.field_mlp = nn.Sequential(
            MLPBlock(hidden_dim + coord_dim, hidden_dim),
            MLPBlock(hidden_dim, hidden_dim),
            MLPBlock(hidden_dim, hidden_dim),
            nn.Linear(hidden_dim, 6),
        )

        self._hidden_dim = hidden_dim

    # ── Forward ───────────────────────────────────────────────────────────────

    def forward(
        self,
        p: torch.Tensor,
        r: torch.Tensor,
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """
        Parameters
        ----------
        p : torch.Tensor [B, 5]
            Normalised geometry parameters.
        r : torch.Tensor [B, N, 2] or [N, 2]
            Spatial evaluation coordinates (same units as dataset grid).

        Returns
        -------
        field_profile : torch.Tensor [B, 6, N]
            Six-component (Ex,Ey,Ez real+imag) field profile at each point.
        n_ef          : torch.Tensor [B, 1]
            Predicted effective refractive index.
        """
        B = p.shape[0]
        N = r.shape[-2]

        # ── 1. Encode geometry ───────────────────────────────────────────────
        geom_feat = self.geom_encoder(p)         # [B, hidden_dim]

        # ── 2. Predict n_eff (geometry-only) ────────────────────────────────
        n_ef = self.neff_head(geom_feat)          # [B, 1]

        # ── 3. Decode fields ─────────────────────────────────────────────────
        # Normalise coords to match TrunkNet's internal scale divisor
        scale = torch.tensor([30.0, 20.0], device=r.device, dtype=r.dtype)
        
        if r.dim() == 3:
            coords_norm = r / scale                   # [B, N, 2]
            # Broadcast geometry features to every spatial point
            geom_exp = geom_feat.unsqueeze(1).expand(-1, N, -1)  # [B, N, hidden_dim]
            field_in  = torch.cat([geom_exp, coords_norm], dim=-1)  # [B, N, hidden_dim+2]
            fields    = torch.tanh(self.field_mlp(field_in))        # [B, N, 6]
            fields    = fields.transpose(1, 2)                       # [B, 6, N]
            return (fields, n_ef)
        else:
            # Coordinate tensor is 2D: [N, 2] (single grid case, B=1)
            coords_norm = (r / scale).unsqueeze(0)   # [1, N, 2]
            geom_exp = geom_feat.unsqueeze(1).expand(-1, N, -1)  # [1, N, hidden_dim]
            field_in  = torch.cat([geom_exp, coords_norm], dim=-1)  # [1, N, hidden_dim+2]
            fields    = torch.tanh(self.field_mlp(field_in))        # [1, N, 6]
            return (fields.squeeze(0), n_ef)

    # ── Utility ───────────────────────────────────────────────────────────────

    def count_parameters(self) -> int:
        """Return total trainable parameter count."""
        return sum(p.numel() for p in self.parameters() if p.requires_grad)
