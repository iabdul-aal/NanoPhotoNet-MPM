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

from pathlib import Path



import numpy as np

import torch

from models import UnifiedNanoPhotoNet

from physics import alpha_db_cm_to_np_per_m



DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / 'data'



class WaveguideGAOptimizer:



    def __init__(self, data_dir: str | Path | None=None, pop_size: int=30, generations: int=20, w_range: tuple[float, float]=(100.0, 1000.0), h_range: tuple[float, float]=(100.0, 1000.0), verbose: bool=True):

        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

        self.pop_size = pop_size

        self.generations = generations

        self.data_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR

        self.w_min, self.w_max = w_range

        self.h_min, self.h_max = h_range

        self.verbose = verbose

        self.model = UnifiedNanoPhotoNet(branch_in=5, trunk_in=2, hidden_dim=256, synthesis_dim=128, cwe_hidden_dim=128).to(self.device)

        checkpoint_dir = Path(__file__).resolve().parents[1] / 'checkpoints'
        checkpoint = checkpoint_dir / 'unified_model.pth'

        if not checkpoint.exists() and data_dir is not None:

            fallback = Path(data_dir) / 'checkpoints' / 'unified_model.pth'

            if fallback.exists():

                checkpoint = fallback

        if checkpoint.exists():

            self.model.load_state_dict(torch.load(checkpoint, map_location=self.device))

            if self.verbose:

                print(f"Loaded surrogate model checkpoint from {checkpoint}")

        else:

            raise FileNotFoundError(f'Checkpoint not found: {checkpoint}')

        self.model.eval()

        self.coords = self._make_coords()



    def _make_coords(self) -> torch.Tensor:

        x_norm = np.linspace(-30.0, 30.0, 128)

        y_norm = np.linspace(-20.0, 20.0, 128)

        xx, yy = np.meshgrid(x_norm, y_norm)

        coords = np.stack([xx.flatten(), yy.flatten()], axis=-1)

        return torch.tensor(coords, dtype=torch.float32, device=self.device).unsqueeze(0)



    def evaluate_fitness(self, w: float, h: float) -> tuple[float, float, float]:

        geom_p = torch.tensor([[w / 1000.0, h / 1000.0, 1.0, 1.0, 1.0]], dtype=torch.float32, device=self.device)

        geom_s = torch.tensor([[w / 1000.0, h / 1000.0, 2.0, 0.0, 1.0]], dtype=torch.float32, device=self.device)

        with torch.no_grad():

            fields_p, n_ef_p = self.model.transverse_solver(geom_p, self.coords)

            fields_s, n_ef_s = self.model.transverse_solver(geom_s, self.coords)

            K, delta_beta = self.model.physics_converter(fields_p, fields_s, n_ef_p, n_ef_s)

            z_val = torch.tensor([[0.005]], dtype=torch.float32, device=self.device)

            alpha_db = torch.tensor([[5.0, 2.0, 2.0]], dtype=torch.float32, device=self.device)

            alpha_vals = alpha_db_cm_to_np_per_m(alpha_db)

            ic_vals = torch.tensor([[1.0, 0.001, 0.001]], dtype=torch.float32, device=self.device)

            state_prop = torch.cat([K, delta_beta, alpha_vals, ic_vals, z_val], dim=-1)

            pred_envelopes = self.model.propagator(state_prop)

            signal_power = pred_envelopes[0, 2] ** 2 + pred_envelopes[0, 3] ** 2

            pm_norm = torch.abs(delta_beta).item() / 1000000.0

            overlap_reward = float(K.cpu().item())

            brightness = float(signal_power.cpu().item())

            fitness = pm_norm - 0.1 * overlap_reward - 0.05 * brightness

        return (fitness, abs(float(delta_beta.cpu().item())), brightness)



    def run_optimization(self) -> tuple[float, float]:

        if self.verbose:

            print(f"Starting Genetic Algorithm optimization (pop_size={self.pop_size}, generations={self.generations})...")

        population = np.random.rand(self.pop_size, 2)

        population[:, 0] = self.w_min + population[:, 0] * (self.w_max - self.w_min)

        population[:, 1] = self.h_min + population[:, 1] * (self.h_max - self.h_min)

        best_geom = (float(population[0, 0]), float(population[0, 1]))

        best_fitness = float('inf')

        for gen in range(self.generations):

            fitness_scores = []

            for ind in range(self.pop_size):

                w, h = population[ind]

                fit, _, _ = self.evaluate_fitness(float(w), float(h))

                fitness_scores.append(fit)

                if fit < best_fitness:

                    best_fitness = fit

                    best_geom = (float(w), float(h))

            sorted_indices = np.argsort(fitness_scores)

            population = population[sorted_indices]

            elite_size = max(2, int(self.pop_size * 0.15))

            new_population = population[:elite_size].copy()

            while len(new_population) < self.pop_size:

                p1_idx = np.min(np.random.randint(0, self.pop_size, 3))

                p2_idx = np.min(np.random.randint(0, self.pop_size, 3))

                p1, p2 = (population[p1_idx], population[p2_idx])

                alpha = np.random.rand()

                child = alpha * p1 + (1.0 - alpha) * p2

                if np.random.rand() < 0.2:

                    child += np.random.randn(2) * np.array([35.0, 35.0])

                child[0] = np.clip(child[0], self.w_min, self.w_max)

                child[1] = np.clip(child[1], self.h_min, self.h_max)

                new_population = np.vstack([new_population, child])

            population = new_population

            if self.verbose:

                print(f"Generation {gen+1}/{self.generations}: Best Fitness = {best_fitness:.6f}, Best Geometry = {best_geom[0]:.2f} x {best_geom[1]:.2f} nm")

        if self.verbose:

            print(f"\nOptimization complete! Best design found: w = {best_geom[0]:.2f} nm, h = {best_geom[1]:.2f} nm, Fitness = {best_fitness:.6f}")

        return best_geom

if __name__ == '__main__':

    parser = argparse.ArgumentParser(description='Run the NanoPhotoNet-MPM geometry optimizer.')

    parser.add_argument('--data-dir', default=None)

    parser.add_argument('--pop-size', type=int, default=30)

    parser.add_argument('--generations', type=int, default=20)

    parser.add_argument('--quiet', action='store_true')

    args = parser.parse_args()

    optimizer = WaveguideGAOptimizer(data_dir=args.data_dir, pop_size=args.pop_size, generations=args.generations, verbose=not args.quiet)

    optimizer.run_optimization()

