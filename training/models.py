# Copyright (c) 2026 Islam I. Abdulaal (Alexandria University, es-eslam.ibrahim2026@alexu.edu.eg)
# and Omar A. M. Abdelraouf (IMRE, A*STAR, omar_abdelrahman@a-star.edu.sg). All rights reserved.
#
# Licensed under the MIT License (the "License"); you may not use this file except in compliance
# with the License. You may obtain a copy of the License at
#
#     https://opensource.org/licenses/MIT
#
# Unless required by applicable law or agreed to in writing, software distributed under the License
# is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express
# or implied. See the License for the specific language governing permissions and limitations under
# the License.

import math
import numpy as np



import torch

import torch.nn as nn

try:
    from .physics import PhysicsConversionBlock
except ImportError:
    from physics import PhysicsConversionBlock





class RFFEmbedding(nn.Module):



    def __init__(self, in_features=2, out_features=512, sigma=10.0):

        super().__init__()

        self.in_features = in_features

        self.out_features = out_features

        self.proj_dim = out_features // 2

        B = torch.randn(self.proj_dim, in_features) * sigma

        self.register_buffer('B', B)



    def forward(self, r):

        projected = torch.matmul(r, self.B.t())

        sin_part = torch.sin(projected)

        cos_part = torch.cos(projected)

        return torch.cat([sin_part, cos_part], dim=-1) / math.sqrt(self.proj_dim)



class MLPBlock(nn.Module):



    def __init__(self, in_dim, out_dim):

        super().__init__()

        self.linear = nn.Linear(in_dim, out_dim)

        self.ln = nn.LayerNorm(out_dim)

        self.activation = nn.GELU()



    def forward(self, x):

        return self.activation(self.ln(self.linear(x)))



class BranchNet(nn.Module):



    def __init__(self, in_features=5, hidden_dim=256, synthesis_dim=128):

        super().__init__()

        self.mlp = nn.Sequential(MLPBlock(in_features, hidden_dim), MLPBlock(hidden_dim, hidden_dim), MLPBlock(hidden_dim, hidden_dim))

        self.proj_fields = nn.Linear(hidden_dim, 6 * synthesis_dim)

        self.index_head = nn.Sequential(nn.Linear(hidden_dim, 64), nn.LayerNorm(64), nn.GELU(), nn.Linear(64, 1))



    def forward(self, p):

        features = self.mlp(p)

        fields_features = self.proj_fields(features)

        n_ef = self.index_head(features)

        return (fields_features, n_ef)



class TrunkNet(nn.Module):



    def __init__(self, in_features=2, embedding_dim=512, hidden_dim=256, synthesis_dim=128, rff_sigma=10.0):

        super().__init__()

        self.rff = RFFEmbedding(in_features, embedding_dim, sigma=rff_sigma)

        self.mlp = nn.Sequential(MLPBlock(embedding_dim, hidden_dim), MLPBlock(hidden_dim, hidden_dim), MLPBlock(hidden_dim, synthesis_dim))



    def forward(self, r):

        scale = torch.tensor([30.0, 20.0], device=r.device, dtype=r.dtype)

        embedded = self.rff(r / scale)

        return self.mlp(embedded)



class EigenmodeDeepONet(nn.Module):



    def __init__(self, branch_in=5, trunk_in=2, hidden_dim=256, synthesis_dim=128, rff_sigma=10.0):

        super().__init__()

        self.synthesis_dim = synthesis_dim

        self.branch = BranchNet(branch_in, hidden_dim, synthesis_dim)

        self.trunk = TrunkNet(trunk_in, 512, 512, synthesis_dim, rff_sigma=rff_sigma)



    def forward(self, p, r):

        if r.dim() == 3 and p.dim() == 2:

            branch_feats, n_ef = self.branch(p)

            batch_size, n_points, _ = r.shape

            trunk_feats = self.trunk(r[0])

            trunk_feats = trunk_feats.unsqueeze(0).expand(batch_size, -1, -1)

            branch_fields = branch_feats.view(batch_size, 6, self.synthesis_dim)

            field_profile = torch.tanh(torch.bmm(branch_fields, trunk_feats.transpose(1, 2)))

            return (field_profile, n_ef)

        else:

            branch_feats, n_ef = self.branch(p)

            trunk_feats = self.trunk(r)

            branch_fields = branch_feats.view(-1, 6, self.synthesis_dim)

            field_profile = torch.tanh(torch.sum(branch_fields * trunk_feats.unsqueeze(1), dim=-1))

            return (field_profile, n_ef)



class CWEPINN(nn.Module):



    def __init__(self, in_features=9, hidden_dim=128, out_features=6):

        super().__init__()

        self.length_scale = 0.005

        self.output_scale = 0.1

        self.mlp = nn.Sequential(nn.Linear(in_features, hidden_dim), nn.Tanh(), nn.Linear(hidden_dim, hidden_dim), nn.Tanh(), nn.Linear(hidden_dim, hidden_dim), nn.Tanh(), nn.Linear(hidden_dim, out_features))



    def forward(self, state):

        scaled = state.clone()

        scaled[:, 0:1] = torch.clamp(state[:, 0:1], 0.0, 5.0)

        scaled[:, 1:2] = torch.clamp(state[:, 1:2] * 1e-06, -5.0, 5.0)

        scaled[:, 2:5] = torch.clamp(state[:, 2:5] / 100.0, 0.0, 5.0)

        scaled[:, 5:8] = torch.clamp(state[:, 5:8], -2.0, 2.0)

        z = torch.clamp(state[:, 8:9], min=0.0)

        scaled[:, 8:9] = torch.clamp(z / self.length_scale, 0.0, 4.0)

        raw = self.mlp(scaled)

        alpha = torch.clamp(state[:, 2:5], min=0.0, max=500.0)

        ic = state[:, 5:8]

        decay = torch.exp(-0.5 * alpha * z)

        zeros = torch.zeros_like(z)

        base = torch.cat([ic[:, 0:1] * decay[:, 0:1], zeros, ic[:, 1:2] * decay[:, 1:2], zeros, ic[:, 2:3] * decay[:, 2:3], zeros], dim=-1)

        gate = torch.tanh(z / self.length_scale)

        return base + gate * self.output_scale * raw



class ResBlock(nn.Module):
    def __init__(self, dim, activation=nn.SiLU):
        super().__init__()
        self.linear1 = nn.Linear(dim, dim)
        self.linear2 = nn.Linear(dim, dim)
        self.act = activation()
        
    def forward(self, x):
        return x + self.linear2(self.act(self.linear1(self.act(x))))

class CombinedPINN(nn.Module):
    def __init__(self, in_features=15, hidden_dim=256, out_features=10):
        super().__init__()
        self.length_scale = 0.005
        self.output_scale = 0.1
        
        self.input_layer = nn.Sequential(
            nn.Linear(in_features, hidden_dim),
            nn.SiLU()
        )
        self.res_blocks = nn.Sequential(
            ResBlock(hidden_dim, nn.SiLU),
            ResBlock(hidden_dim, nn.SiLU),
            ResBlock(hidden_dim, nn.SiLU)
        )
        
        self.class_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, 6)
        )
        self.quant_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim),
            nn.SiLU(),
            nn.Linear(hidden_dim, 4)
        )
        
    def forward(self, state):
        K = state[:, 0:1]
        db = state[:, 1:2]
        alpha = state[:, 2:5]
        ic = state[:, 5:8]
        z = state[:, 8:9]
        
        K_scaled = torch.clamp(K, 0.0, 5.0)
        db_scaled = torch.clamp(db * 1e-06, -5.0, 5.0)
        alpha_scaled = torch.clamp(alpha / 100.0, 0.0, 5.0)
        ic_scaled = torch.clamp(ic, -2.0, 2.0)
        z_scaled = torch.clamp(z / self.length_scale, 0.0, 4.0)
        
        base_features = [K_scaled, db_scaled, alpha_scaled, ic_scaled, z_scaled]
        
        z_enc = []
        for n in range(1, 3):
            val = n * np.pi * z / self.length_scale
            z_enc.append(torch.sin(val))
            z_enc.append(torch.cos(val))
            
        db_z = db * z
        pm_enc = [torch.sin(db_z), torch.cos(db_z)]
        
        features = torch.cat(base_features + z_enc + pm_enc, dim=-1)
        shared_feat = self.res_blocks(self.input_layer(features))
        
        class_feat = self.class_head(shared_feat)
        quant_feat = self.quant_head(shared_feat)
        
        decay = torch.exp(-0.5 * alpha * z)
        zeros = torch.zeros_like(z)
        
        base_classical = torch.cat([
            ic[:, 0:1] * decay[:, 0:1], zeros,
            ic[:, 1:2] * decay[:, 1:2], zeros,
            ic[:, 2:3] * decay[:, 2:3], zeros
        ], dim=-1)
        
        gate = torch.tanh(z / self.length_scale)
        pred_classical = base_classical + gate * self.output_scale * class_feat
        
        scale_ns = (K * z) ** 2
        scale_ni = (K * z) ** 2
        scale_corr = (K * z)
        
        pred_quantum = torch.cat([
            scale_ns * quant_feat[:, 0:1],
            scale_ni * quant_feat[:, 1:2],
            scale_corr * quant_feat[:, 2:3],
            scale_corr * quant_feat[:, 3:4]
        ], dim=-1)
        
        return torch.cat([pred_classical, pred_quantum], dim=-1)

class QuantumPINN(nn.Module):
    def __init__(self, in_features=6, hidden_dim=128, out_features=4):
        super().__init__()
        self.length_scale = 0.005
        self.output_scale = 0.1
        self.mlp = nn.Sequential(
            nn.Linear(in_features, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.Tanh(),
            nn.Linear(hidden_dim, out_features)
        )
        
    def forward(self, state):
        scaled = state.clone()
        scaled[:, 0:1] = torch.clamp(state[:, 0:1], 0.0, 5.0)
        scaled[:, 1:2] = torch.clamp(state[:, 1:2] * 1e-06, -5.0, 5.0)
        scaled[:, 2:5] = torch.clamp(state[:, 2:5] / 100.0, 0.0, 5.0)
        z = torch.clamp(state[:, 5:6], min=0.0)
        scaled[:, 5:6] = torch.clamp(z / self.length_scale, 0.0, 4.0)
        
        raw = self.mlp(scaled)
        K = state[:, 0:1]
        scale_ns = (K * z) ** 2
        scale_ni = (K * z) ** 2
        scale_corr = (K * z)
        
        pred_quantum = torch.cat([
            scale_ns * raw[:, 0:1],
            scale_ni * raw[:, 1:2],
            scale_corr * raw[:, 2:3],
            scale_corr * raw[:, 3:4]
        ], dim=-1)
        return pred_quantum

class UnifiedNanoPhotoNet(nn.Module):
    def __init__(self, branch_in=5, trunk_in=2, hidden_dim=256, synthesis_dim=128, cwe_hidden_dim=128, rff_sigma=10.0, use_combined_pinn=False):
        super().__init__()
        self.transverse_solver = EigenmodeDeepONet(branch_in, trunk_in, hidden_dim, synthesis_dim, rff_sigma=rff_sigma)
        if use_combined_pinn:
            self.propagator = CombinedPINN(in_features=15, hidden_dim=cwe_hidden_dim, out_features=10)
        else:
            self.propagator = CWEPINN(in_features=9, hidden_dim=cwe_hidden_dim, out_features=6)
        self.physics_converter = PhysicsConversionBlock()



    def forward(self, geom, coords, z_colloc, alpha_vals, ic_vals, z_zero=None):

        pred_fields, pred_n_ef = self.transverse_solver(geom, coords)

        batch_size_curr = geom.size(0)

        if batch_size_curr >= 2:

            fields_pump = pred_fields[0::2]

            fields_signal = pred_fields[1::2]

            n_ef_p = pred_n_ef[0::2]

            n_ef_s = pred_n_ef[1::2]

            min_len = min(fields_pump.size(0), fields_signal.size(0))

            fields_pump = fields_pump[:min_len]

            fields_signal = fields_signal[:min_len]

            n_ef_p = n_ef_p[:min_len]

            n_ef_s = n_ef_s[:min_len]

            K, delta_beta = self.physics_converter(fields_pump, fields_signal, n_ef_p, n_ef_s)

        else:

            device = geom.device

            K = torch.tensor([[100.0]], device=device)

            delta_beta = torch.tensor([[10.0]], device=device)

        state_colloc = torch.cat([K, delta_beta, alpha_vals, ic_vals, z_colloc], dim=-1)

        pred_envelopes_colloc = self.propagator(state_colloc)

        if z_zero is not None:

            state_zero = torch.cat([K, delta_beta, alpha_vals, ic_vals, z_zero], dim=-1)

            pred_envelopes_zero = self.propagator(state_zero)

        else:

            pred_envelopes_zero = None

        return {'pred_fields': pred_fields, 'pred_n_ef': pred_n_ef, 'K': K, 'delta_beta': delta_beta, 'pred_envelopes_colloc': pred_envelopes_colloc, 'pred_envelopes_zero': pred_envelopes_zero}

