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

from __future__ import annotations



import argparse

import json

import os

import time

from pathlib import Path



import torch

import torch.optim as optim

from dataset import FDEWaveguideDataset, FDEWaveguidePairDataset

from models import UnifiedNanoPhotoNet

from physics import (

    alpha_db_cm_to_np_per_m,

    compute_bc_residuals,

    compute_cwe_residuals,

    compute_helm_residuals,

    solve_cwe_rk4,

)

from torch.utils.data import DataLoader



import wandb



os.environ['WANDB_MODE'] = 'offline'

DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / 'data'
DEFAULT_CHECKPOINT_DIR = Path(__file__).resolve().parents[1] / 'checkpoints'



def weighted_field_mse(pred_fields: torch.Tensor, target_fields: torch.Tensor) -> torch.Tensor:

    target_energy = torch.mean(target_fields ** 2, dim=1, keepdim=True)

    norm = torch.amax(target_energy, dim=-1, keepdim=True).clamp_min(1e-08)

    weights = 1.0 + 25.0 * target_energy / norm

    return torch.sum((pred_fields - target_fields) ** 2 * weights) / (torch.sum(weights) * pred_fields.size(1))



def modal_overlap_loss(pred_fields: torch.Tensor, target_fields: torch.Tensor) -> torch.Tensor:

    eps = 1e-08

    pred_mag = torch.sqrt(torch.sum(pred_fields ** 2, dim=1) + eps)

    target_mag = torch.sqrt(torch.sum(target_fields ** 2, dim=1) + eps)

    numerator = torch.sum(pred_mag * target_mag, dim=-1)

    denominator = torch.sqrt(torch.sum(pred_mag ** 2, dim=-1) * torch.sum(target_mag ** 2, dim=-1)).clamp_min(eps)

    return 1.0 - torch.mean(numerator / denominator)



def signed_vector_overlap_loss(pred_fields: torch.Tensor, target_fields: torch.Tensor) -> torch.Tensor:

    eps = 1e-08

    pred_flat = pred_fields.reshape(pred_fields.size(0), -1)

    target_flat = target_fields.reshape(target_fields.size(0), -1)

    numerator = torch.sum(pred_flat * target_flat, dim=-1).abs()

    denominator = torch.sqrt(torch.sum(pred_flat ** 2, dim=-1) * torch.sum(target_flat ** 2, dim=-1)).clamp_min(eps)

    return 1.0 - torch.mean(numerator / denominator)



def _mean_or_zero(total: float, count: int) -> float:

    return total / max(count, 1)



def _cwe_batch_loss(model: UnifiedNanoPhotoNet, geom_pair: torch.Tensor, coords_pair: torch.Tensor, n_collocation: int, length_m: float, training: bool) -> tuple[torch.Tensor, dict[str, float]]:

    device = geom_pair.device

    n_pairs = geom_pair.size(0)

    geom_flat = geom_pair.reshape(n_pairs * 2, 5)

    coords_flat = coords_pair.reshape(n_pairs * 2, coords_pair.size(-2), 2)

    with torch.no_grad():

        pred_fields, pred_n_ef = model.transverse_solver(geom_flat, coords_flat)

        fields_pump = pred_fields[0::2]

        fields_signal = pred_fields[1::2]

        n_ef_p = pred_n_ef[0::2]

        n_ef_s = pred_n_ef[1::2]

        K, delta_beta = model.physics_converter(fields_pump, fields_signal, n_ef_p, n_ef_s)

    if training:

        z = torch.rand(n_pairs * n_collocation, 1, device=device) * length_m

        seed_signal = 10.0 ** (-4.0 + 2.0 * torch.rand(n_pairs, 1, device=device))

        seed_idler = 10.0 ** (-4.0 + 2.0 * torch.rand(n_pairs, 1, device=device))

    else:

        z_grid = torch.linspace(0.05, 1.0, n_collocation, device=device).view(1, n_collocation, 1) * length_m

        z = z_grid.expand(n_pairs, -1, -1).reshape(n_pairs * n_collocation, 1)

        seed_signal = torch.full((n_pairs, 1), 0.001, device=device)

        seed_idler = torch.full((n_pairs, 1), 0.001, device=device)

    z = z.requires_grad_(True)

    K_rep = K.repeat_interleave(n_collocation, dim=0)

    delta_beta_rep = delta_beta.repeat_interleave(n_collocation, dim=0)

    alpha_db = torch.tensor([[5.0, 2.0, 2.0]], dtype=geom_pair.dtype, device=device).repeat(n_pairs, 1)

    alpha = alpha_db_cm_to_np_per_m(alpha_db).repeat_interleave(n_collocation, dim=0)

    ic_vals = torch.cat([torch.ones_like(seed_signal), seed_signal, seed_idler], dim=-1).repeat_interleave(n_collocation, dim=0)

    state = torch.cat([K_rep, delta_beta_rep, alpha, ic_vals, z], dim=-1)

    pred_envelopes = model.propagator(state)

    with torch.no_grad():

        ref_envelopes = solve_cwe_rk4(z.detach(), K_rep.detach(), delta_beta_rep.detach(), alpha.detach(), ic_vals.detach(), steps=64)

    residuals = compute_cwe_residuals(z, pred_envelopes, K_rep, delta_beta_rep, alpha)

    loss_cwe = residuals['p'] + residuals['s'] + residuals['i']

    loss_ref = torch.mean((pred_envelopes - ref_envelopes) ** 2)

    z_zero = torch.zeros(n_pairs, 1, dtype=geom_pair.dtype, device=device)

    alpha_zero = alpha_db_cm_to_np_per_m(alpha_db)

    ic_zero = torch.cat([torch.ones_like(seed_signal), seed_signal, seed_idler], dim=-1)

    state_zero = torch.cat([K, delta_beta, alpha_zero, ic_zero, z_zero], dim=-1)

    pred_zero = model.propagator(state_zero)

    target_zero = torch.cat([ic_zero[:, 0:1], torch.zeros_like(ic_zero[:, 0:1]), ic_zero[:, 1:2], torch.zeros_like(ic_zero[:, 1:2]), ic_zero[:, 2:3], torch.zeros_like(ic_zero[:, 2:3])], dim=-1)

    loss_ic = torch.mean((pred_zero - target_zero) ** 2)

    loss_total = loss_ref + 2.0 * loss_cwe + 10.0 * loss_ic

    stats = {'loss_ref': float(loss_ref.detach().cpu()), 'loss_cwe': float(loss_cwe.detach().cpu()), 'loss_ic': float(loss_ic.detach().cpu()), 'K_mean': float(K.mean().detach().cpu()), 'delta_beta_abs_mean': float(delta_beta.abs().mean().detach().cpu())}

    return (loss_total, stats)



def train_nanophotonet(data_dir: str | Path | None=None, epochs: int=200, batch_size: int=8, lr: float=0.0005, resume_from: str | None=None, accumulation_steps: int=2, grid_size: int=64, stage2_collocation: int=6, lambda_helm: float=1.0, rff_sigma: float=10.0, model_filename: str = 'unified_model.pth', metrics_filename: str = 'training_metrics.json') -> dict:

    torch.manual_seed(42)

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

    data_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR

    pass

    pass

    wandb.init(project='nanophotonet-mpm', config={'epochs': epochs, 'batch_size': batch_size, 'learning_rate': lr, 'architecture': 'paired_stage2_weighted_fields', 'accumulation_steps': accumulation_steps, 'grid_size': grid_size, 'stage2_collocation': stage2_collocation, 'lambda_helm': lambda_helm, 'rff_sigma': rff_sigma})

    dataset = FDEWaveguideDataset(data_dir=data_dir, grid_size=grid_size)

    pair_dataset = FDEWaveguidePairDataset(dataset)

    generator = torch.Generator().manual_seed(42)

    train_size = int(0.8 * len(dataset))

    val_size = len(dataset) - train_size

    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size], generator=generator)

    pair_train_size = int(0.8 * len(pair_dataset))

    pair_val_size = len(pair_dataset) - pair_train_size

    pair_train, pair_val = torch.utils.data.random_split(pair_dataset, [pair_train_size, pair_val_size], generator=generator)

    dataloader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True, num_workers=0)

    val_dataloader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False, num_workers=0)

    pair_loader = DataLoader(pair_train, batch_size=max(1, batch_size // 2), shuffle=True, num_workers=0)

    pair_val_loader = DataLoader(pair_val, batch_size=max(1, batch_size // 2), shuffle=False, num_workers=0)

    pass

    pass

    model = UnifiedNanoPhotoNet(branch_in=5, trunk_in=2, hidden_dim=256, synthesis_dim=128, cwe_hidden_dim=128, rff_sigma=rff_sigma).to(device)

    if resume_from and os.path.exists(resume_from):

        pass

        model.load_state_dict(torch.load(resume_from, map_location=device))

    mse_criterion = torch.nn.MSELoss()

    metrics = {'stage1': {'epoch': [], 'loss_total': [], 'loss_neff_data': [], 'loss_fields_data': [], 'loss_field_overlap': [], 'loss_helm': [], 'loss_bc_total': [], 'val_loss_total': [], 'val_loss_neff_data': [], 'val_loss_fields_data': [], 'val_loss_field_overlap': [], 'val_loss_helm': [], 'val_loss_bc_total': [], 'lr': []}, 'stage2': {'epoch': [], 'loss_total': [], 'loss_ref': [], 'loss_cwe': [], 'loss_ic': [], 'val_loss_total': [], 'val_loss_ref': [], 'val_loss_cwe': [], 'val_loss_ic': [], 'K_mean': [], 'delta_beta_abs_mean': [], 'lr': []}}

    checkpoint_dir = DEFAULT_CHECKPOINT_DIR
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    pass

    optimizer_eig = optim.AdamW(model.transverse_solver.parameters(), lr=lr, weight_decay=0.0001)

    scheduler_eig = optim.lr_scheduler.CosineAnnealingLR(optimizer_eig, T_max=epochs, eta_min=1e-06)

    t0 = time.time()

    for epoch in range(epochs):

        model.transverse_solver.train()

        totals = {k: 0.0 for k in ['loss', 'neff', 'field', 'overlap', 'helm', 'bc']}

        n_batches = 0

        optimizer_eig.zero_grad()

        for step, batch in enumerate(dataloader):

            geom = batch['geom'].to(device)

            n_ef_target = batch['n_ef'].to(device)

            coords = batch['coords'].to(device)

            fields_target = batch['fields'].to(device)

            pred_fields, pred_n_ef = model.transverse_solver(geom, coords)

            grid = int(coords.shape[1] ** 0.5)

            loss_index = mse_criterion(pred_n_ef, n_ef_target)

            loss_fields = weighted_field_mse(pred_fields, fields_target)

            loss_overlap = modal_overlap_loss(pred_fields, fields_target) + signed_vector_overlap_loss(pred_fields, fields_target)

            loss_bc = compute_bc_residuals(pred_fields, grid)

            peak_power = torch.amax(torch.sum(pred_fields ** 2, dim=1), dim=1)

            loss_norm = torch.mean((peak_power - 1.0) ** 2)

            loss_bc_total = loss_bc + loss_norm

            loss_helm = compute_helm_residuals(pred_fields, pred_n_ef, geom, grid)

            loss_eig = 100.0 * loss_index + 20.0 * loss_fields + 5.0 * loss_overlap + 2.0 * loss_bc_total + lambda_helm * loss_helm

            (loss_eig / accumulation_steps).backward()

            if (step + 1) % accumulation_steps == 0 or step + 1 == len(dataloader):

                torch.nn.utils.clip_grad_norm_(model.transverse_solver.parameters(), max_norm=1.0)

                optimizer_eig.step()

                optimizer_eig.zero_grad()

            totals['loss'] += float(loss_eig.detach().cpu())

            totals['neff'] += float(loss_index.detach().cpu())

            totals['field'] += float(loss_fields.detach().cpu())

            totals['overlap'] += float(loss_overlap.detach().cpu())

            totals['helm'] += float(loss_helm.detach().cpu())

            totals['bc'] += float(loss_bc_total.detach().cpu())

            n_batches += 1

        scheduler_eig.step()

        current_lr = scheduler_eig.get_last_lr()[0]

        train_avg = {k: _mean_or_zero(v, n_batches) for k, v in totals.items()}

        model.transverse_solver.eval()

        val_totals = {k: 0.0 for k in ['loss', 'neff', 'field', 'overlap', 'helm', 'bc']}

        val_batches = 0

        with torch.no_grad():

            for batch in val_dataloader:

                geom = batch['geom'].to(device)

                n_ef_target = batch['n_ef'].to(device)

                coords = batch['coords'].to(device)

                fields_target = batch['fields'].to(device)

                pred_fields, pred_n_ef = model.transverse_solver(geom, coords)

                grid = int(coords.shape[1] ** 0.5)

                v_loss_index = mse_criterion(pred_n_ef, n_ef_target)

                v_loss_fields = weighted_field_mse(pred_fields, fields_target)

                v_loss_overlap = modal_overlap_loss(pred_fields, fields_target) + signed_vector_overlap_loss(pred_fields, fields_target)

                v_loss_bc = compute_bc_residuals(pred_fields, grid)

                v_peak_power = torch.amax(torch.sum(pred_fields ** 2, dim=1), dim=1)

                v_loss_norm = torch.mean((v_peak_power - 1.0) ** 2)

                v_loss_bc_total = v_loss_bc + v_loss_norm

                v_loss_helm = compute_helm_residuals(pred_fields, pred_n_ef, geom, grid)

                v_loss_eig = 100.0 * v_loss_index + 20.0 * v_loss_fields + 5.0 * v_loss_overlap + 2.0 * v_loss_bc_total + lambda_helm * v_loss_helm

                val_totals['loss'] += float(v_loss_eig.cpu())

                val_totals['neff'] += float(v_loss_index.cpu())

                val_totals['field'] += float(v_loss_fields.cpu())

                val_totals['overlap'] += float(v_loss_overlap.cpu())

                val_totals['helm'] += float(v_loss_helm.cpu())

                val_totals['bc'] += float(v_loss_bc_total.cpu())

                val_batches += 1

        val_avg = {k: _mean_or_zero(v, val_batches) for k, v in val_totals.items()}

        s1 = metrics['stage1']

        s1['epoch'].append(epoch + 1)

        s1['loss_total'].append(train_avg['loss'])

        s1['loss_neff_data'].append(train_avg['neff'])

        s1['loss_fields_data'].append(train_avg['field'])

        s1['loss_field_overlap'].append(train_avg['overlap'])

        s1['loss_helm'].append(train_avg['helm'])

        s1['loss_bc_total'].append(train_avg['bc'])

        s1['val_loss_total'].append(val_avg['loss'])

        s1['val_loss_neff_data'].append(val_avg['neff'])

        s1['val_loss_fields_data'].append(val_avg['field'])

        s1['val_loss_field_overlap'].append(val_avg['overlap'])

        s1['val_loss_helm'].append(val_avg['helm'])

        s1['val_loss_bc_total'].append(val_avg['bc'])

        s1['lr'].append(current_lr)

        wandb.log({'epoch': epoch + 1, 'stage': 1, 'eigenmode_loss': train_avg['loss'], 'loss_neff_data': train_avg['neff'], 'loss_fields_data': train_avg['field'], 'loss_field_overlap': train_avg['overlap'], 'loss_helm': train_avg['helm'], 'loss_bc_total': train_avg['bc'], 'val_eigenmode_loss': val_avg['loss'], 'val_loss_neff_data': val_avg['neff'], 'val_loss_fields_data': val_avg['field'], 'val_loss_field_overlap': val_avg['overlap'], 'lr_eig': current_lr})

        if (epoch + 1) % 10 == 0 or epoch == 0:

            elapsed = time.time() - t0

            print(

                f"stage=1 epoch={epoch + 1}/{epochs} "

                f"train_loss={train_avg['loss']:.6g} val_loss={val_avg['loss']:.6g} "

                f"elapsed_s={elapsed:.1f}"

            )

    torch.save(model.transverse_solver.state_dict(), checkpoint_dir / 'transverse_solver.pth')

    pass

    for param in model.transverse_solver.parameters():

        param.requires_grad = False

    model.transverse_solver.eval()

    pass

    optimizer_cwe = optim.AdamW(model.propagator.parameters(), lr=lr, weight_decay=0.0001)

    scheduler_cwe = optim.lr_scheduler.CosineAnnealingLR(optimizer_cwe, T_max=epochs, eta_min=1e-06)

    t1 = time.time()

    for epoch in range(epochs):

        model.propagator.train()

        totals = {k: 0.0 for k in ['loss', 'ref', 'cwe', 'ic', 'K', 'db']}

        n_batches = 0

        optimizer_cwe.zero_grad()

        for step, batch in enumerate(pair_loader):

            geom_pair = batch['geom'].to(device)

            coords_pair = batch['coords'].to(device)

            loss_total, stats = _cwe_batch_loss(model, geom_pair, coords_pair, stage2_collocation, length_m=0.005, training=True)

            (loss_total / accumulation_steps).backward()

            if (step + 1) % accumulation_steps == 0 or step + 1 == len(pair_loader):

                torch.nn.utils.clip_grad_norm_(model.propagator.parameters(), max_norm=1.0)

                optimizer_cwe.step()

                optimizer_cwe.zero_grad()

            totals['loss'] += float(loss_total.detach().cpu())

            totals['ref'] += stats['loss_ref']

            totals['cwe'] += stats['loss_cwe']

            totals['ic'] += stats['loss_ic']

            totals['K'] += stats['K_mean']

            totals['db'] += stats['delta_beta_abs_mean']

            n_batches += 1

        scheduler_cwe.step()

        current_lr = scheduler_cwe.get_last_lr()[0]

        train_avg = {k: _mean_or_zero(v, n_batches) for k, v in totals.items()}

        model.propagator.eval()

        val_totals = {k: 0.0 for k in ['loss', 'ref', 'cwe', 'ic']}

        val_batches = 0

        for batch in pair_val_loader:

            geom_pair = batch['geom'].to(device)

            coords_pair = batch['coords'].to(device)

            loss_total, stats = _cwe_batch_loss(model, geom_pair, coords_pair, stage2_collocation, length_m=0.005, training=False)

            val_totals['loss'] += float(loss_total.detach().cpu())

            val_totals['ref'] += stats['loss_ref']

            val_totals['cwe'] += stats['loss_cwe']

            val_totals['ic'] += stats['loss_ic']

            val_batches += 1

        val_avg = {k: _mean_or_zero(v, val_batches) for k, v in val_totals.items()}

        s2 = metrics['stage2']

        s2['epoch'].append(epoch + 1)

        s2['loss_total'].append(train_avg['loss'])

        s2['loss_ref'].append(train_avg['ref'])

        s2['loss_cwe'].append(train_avg['cwe'])

        s2['loss_ic'].append(train_avg['ic'])

        s2['val_loss_total'].append(val_avg['loss'])

        s2['val_loss_ref'].append(val_avg['ref'])

        s2['val_loss_cwe'].append(val_avg['cwe'])

        s2['val_loss_ic'].append(val_avg['ic'])

        s2['K_mean'].append(train_avg['K'])

        s2['delta_beta_abs_mean'].append(train_avg['db'])

        s2['lr'].append(current_lr)

        wandb.log({'epoch': epoch + 1, 'stage': 2, 'cwe_total_loss': train_avg['loss'], 'L_ref': train_avg['ref'], 'L_CWE': train_avg['cwe'], 'L_IC': train_avg['ic'], 'val_cwe_total_loss': val_avg['loss'], 'val_L_ref': val_avg['ref'], 'val_L_CWE': val_avg['cwe'], 'val_L_IC': val_avg['ic'], 'K_mean': train_avg['K'], 'delta_beta_abs_mean': train_avg['db'], 'lr_cwe': current_lr})

        if (epoch + 1) % 10 == 0 or epoch == 0:

            elapsed = time.time() - t1

            print(

                f"stage=2 epoch={epoch + 1}/{epochs} "

                f"train_loss={train_avg['loss']:.6g} val_loss={val_avg['loss']:.6g} "

                f"elapsed_s={elapsed:.1f}"

            )

    suffix = "_" + model_filename.split('.')[0] if model_filename != 'unified_model.pth' else ''

    torch.save(model.transverse_solver.state_dict(), checkpoint_dir / f'transverse_solver{suffix}.pth')

    torch.save(model.propagator.state_dict(), checkpoint_dir / f'propagator{suffix}.pth')

    torch.save(model.state_dict(), checkpoint_dir / model_filename)

    metrics_path = Path(__file__).resolve().parents[1] / 'manuscript' / 'results' / metrics_filename

    metrics_path.parent.mkdir(parents=True, exist_ok=True)

    with metrics_path.open('w', encoding='utf-8') as f:

        json.dump(metrics, f, indent=2)

    pass

    wandb.finish()

    return metrics

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Train NanoPhotoNet-MPM.')

    parser.add_argument('--data-dir', default=None)

    parser.add_argument('--epochs', type=int, default=200)

    parser.add_argument('--batch-size', type=int, default=8)

    parser.add_argument('--lr', type=float, default=0.0005)

    parser.add_argument('--grid-size', type=int, default=64)

    parser.add_argument('--resume-from', default=None)

    parser.add_argument('--lambda-helm', type=float, default=1.0)

    parser.add_argument('--rff-sigma', type=float, default=10.0)

    parser.add_argument('--model-filename', default='unified_model.pth')

    parser.add_argument('--metrics-filename', default='training_metrics.json')

    args = parser.parse_args()

    train_nanophotonet(data_dir=args.data_dir, epochs=args.epochs, batch_size=args.batch_size, lr=args.lr, grid_size=args.grid_size, resume_from=args.resume_from, lambda_helm=args.lambda_helm, rff_sigma=args.rff_sigma, model_filename=args.model_filename, metrics_filename=args.metrics_filename)

