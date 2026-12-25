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
    def __init__(self, data_dir: str | Path | None=None, pop_size: int=30, generations: int=20, w_range: tuple[float, float]=(150.0, 1000.0), h_range: tuple[float, float]=(150.0, 1000.0), verbose: bool=True):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.pop_size = pop_size
        self.generations = generations
        self.data_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR
        self.w_min, self.w_max = w_range
        self.h_min, self.h_max = h_range
        self.verbose = verbose
        
        # Instantiate model with 10 outputs and 15 features in propagator
        self.model = UnifiedNanoPhotoNet(branch_in=5, trunk_in=2, hidden_dim=256, synthesis_dim=128, cwe_hidden_dim=256).to(self.device)
        
        checkpoint_dir = Path(__file__).resolve().parents[1] / 'checkpoints'
        checkpoint_trans = checkpoint_dir / 'transverse_solver.pth'
        checkpoint_prop = checkpoint_dir / 'combined_propagator.pth'
        
        if not checkpoint_trans.exists() and data_dir is not None:
            checkpoint_trans = Path(data_dir) / 'checkpoints' / 'transverse_solver.pth'
        if not checkpoint_prop.exists() and data_dir is not None:
            checkpoint_prop = Path(data_dir) / 'checkpoints' / 'combined_propagator.pth'
            
        if checkpoint_trans.exists() and checkpoint_prop.exists():
            self.model.transverse_solver.load_state_dict(torch.load(checkpoint_trans, map_location=self.device))
            self.model.propagator.load_state_dict(torch.load(checkpoint_prop, map_location=self.device))
            if self.verbose:
                print(f"Loaded transverse solver from {checkpoint_trans}")
                print(f"Loaded combined propagator from {checkpoint_prop}")
        else:
            raise FileNotFoundError(f"Checkpoints not found: {checkpoint_trans} or {checkpoint_prop}")
            
        self.model.eval()
        self.coords = self._make_coords()

    def _make_coords(self) -> torch.Tensor:
        x_norm = np.linspace(-30.0, 30.0, 128)
        y_norm = np.linspace(-20.0, 20.0, 128)
        xx, yy = np.meshgrid(x_norm, y_norm)
        coords = np.stack([xx.flatten(), yy.flatten()], axis=-1)
        return torch.tensor(coords, dtype=torch.float32, device=self.device).unsqueeze(0)

    def evaluate_fitness(self, w: float, h: float) -> tuple[float, float, float, float, float]:
        geom_p = torch.tensor([[w / 1000.0, h / 1000.0, 1.0, 1.0, 1.0]], dtype=torch.float32, device=self.device)
        geom_s = torch.tensor([[w / 1000.0, h / 1000.0, 2.0, 0.0, 1.0]], dtype=torch.float32, device=self.device)
        
        with torch.no_grad():
            fields_p, neff_p = self.model.transverse_solver(geom_p, self.coords)
            fields_s, neff_s = self.model.transverse_solver(geom_s, self.coords)
            
            # Check if guided (silica cladding index is 1.44)
            if neff_p.item() <= 1.44 or neff_s.item() <= 1.44:
                return 10000.0, float('nan'), 0.0, 0.0, 0.0
                
            Gamma_val, delta_beta = self.model.physics_converter(fields_p, fields_s, neff_p, neff_s)
            
            z_val = torch.tensor([[0.005]], dtype=torch.float32, device=self.device) # 5.0 mm propagation length
            alpha_db = torch.tensor([[5.0, 2.0, 2.0]], dtype=torch.float32, device=self.device)
            alpha_vals = alpha_db_cm_to_np_per_m(alpha_db)
            ic_vals = torch.tensor([[1.0, 1e-6, 1e-6]], dtype=torch.float32, device=self.device)
            
            state_prop = torch.cat([Gamma_val, delta_beta, alpha_vals, ic_vals, z_val], dim=-1)
            pred = self.model.propagator(state_prop)
            
            Ns = float(pred[0, 6].cpu().item())
            Ni = float(pred[0, 7].cpu().item())
            ReM = float(pred[0, 8].cpu().item())
            ImM = float(pred[0, 9].cpu().item())
            
            M_sq = ReM**2 + ImM**2
            CAR = M_sq / (Ns * Ni + 1e-12)
            eta_herald = M_sq / (Ns + 1e-12)
            
            pm_term = abs(delta_beta.item()) / 200.0
            herald_term = -0.6 * np.log10(max(eta_herald, 1e-12) / 1.0)
            car_term = -0.4 * np.log10(max(CAR, 1.0) / 1e5)
            
            fitness = pm_term + herald_term + car_term
            return fitness, abs(delta_beta.item()), Ns, CAR, Gamma_val.item()

    def run_optimization(self) -> tuple[float, float]:
        if self.verbose:
            print(f"Starting Genetic Algorithm optimization (pop_size={self.pop_size}, generations={self.generations})...")
            
        population = np.random.rand(self.pop_size, 2)
        population[:, 0] = self.w_min + population[:, 0] * (self.w_max - self.w_min)
        population[:, 1] = self.h_min + population[:, 1] * (self.h_max - self.h_min)
        
        best_geom = (float(population[0, 0]), float(population[0, 1]))
        best_fitness = float('inf')
        best_metrics = None
        
        for gen in range(self.generations):
            fitness_scores = []
            for ind in range(self.pop_size):
                w, h = population[ind]
                fit, db, ns, car, Gamma_val = self.evaluate_fitness(float(w), float(h))
                fitness_scores.append(fit)
                
                if fit < best_fitness:
                    best_fitness = fit
                    best_geom = (float(w), float(h))
                    best_metrics = (db, ns, car, Gamma_val)
                    
            sorted_indices = np.argsort(fitness_scores)
            population = population[sorted_indices]
            
            elite_size = max(2, int(self.pop_size * 0.15))
            new_population = population[:elite_size].copy()
            
            while len(new_population) < self.pop_size:
                p1_idx = np.min(np.random.randint(0, self.pop_size, 3))
                p2_idx = np.min(np.random.randint(0, self.pop_size, 3))
                p1, p2 = (population[p1_idx], population[p2_idx])
                
                # Blend Crossover (BLX-0.5)
                if np.random.rand() < 0.8:
                    c_w = np.random.uniform(min(p1[0], p2[0]) - 0.5 * abs(p1[0] - p2[0]), max(p1[0], p2[0]) + 0.5 * abs(p1[0] - p2[0]))
                    c_h = np.random.uniform(min(p1[1], p2[1]) - 0.5 * abs(p1[1] - p2[1]), max(p1[1], p2[1]) + 0.5 * abs(p1[1] - p2[1]))
                    child = np.array([c_w, c_h])
                else:
                    child = p1.copy()
                    
                # Gaussian Mutation with decaying step-size
                if np.random.rand() < 0.2:
                    sigma = 35.0 * (1.0 - gen / self.generations)
                    child[0] += np.random.randn() * sigma
                    child[1] += np.random.randn() * sigma
                    
                child[0] = np.clip(child[0], self.w_min, self.w_max)
                child[1] = np.clip(child[1], self.h_min, self.h_max)
                new_population = np.vstack([new_population, child])
                
            population = new_population
            
            if self.verbose and best_metrics:
                print(f"Gen {gen+1:02d}/{self.generations} | Best Fitness: {best_fitness:.6f} | Geom: {best_geom[0]:.2f} x {best_geom[1]:.2f} nm | dB: {best_metrics[0]:.2f} rad/m | Ns: {best_metrics[1]:.2e} | CAR: {best_metrics[2]:.2e}")
                
        if self.verbose and best_metrics:
            print(f"\nOptimization complete! Best design found: w = {best_geom[0]:.2f} nm, h = {best_geom[1]:.2f} nm, Fitness = {best_fitness:.6f}")
            print(f"Phase Mismatch (delta_beta): {best_metrics[0]:.4f} rad/m")
            print(f"Photon Number (Ns):          {best_metrics[1]:.4e}")
            print(f"CAR:                        {best_metrics[2]:.4f}")
            print(f"Coupling Gamma:             {best_metrics[3]:.4f}")
            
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

