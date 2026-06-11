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



from pathlib import Path



import numpy as np

import scipy.io as sio

import torch

from torch.utils.data import Dataset



DEFAULT_DATA_DIR = Path(__file__).resolve().parents[1] / 'data'



def _mat_key(mat: dict, *candidates: str):

    for key in candidates:

        if key in mat:

            return mat[key]

    raise KeyError(f'None of {candidates} found in mat file')



def _make_coords(grid_size: int) -> np.ndarray:

    x_norm = np.linspace(-30.0, 30.0, grid_size, dtype=np.float32)

    y_norm = np.linspace(-20.0, 20.0, grid_size, dtype=np.float32)

    xx, yy = np.meshgrid(x_norm, y_norm)

    return np.stack([xx.reshape(-1), yy.reshape(-1)], axis=-1).astype(np.float32)



class FDEWaveguideDataset(Dataset):



    def __init__(self, data_dir: str | Path | None=None, grid_size: int=128, pump_mode: int=4, signal_mode: int=0, allow_synthetic: bool=False):

        super().__init__()

        self.data_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR

        self.grid_size = int(grid_size)

        self.pump_mode = int(pump_mode)

        self.signal_mode = int(signal_mode)

        self.allow_synthetic = allow_synthetic

        self.samples: list[dict] = []

        self.pairs: list[tuple[int, int]] = []

        self.geometries: list[list[float]] = []

        self.indices: list[float] = []

        self.profiles_db: np.ndarray | None = None

        self.mask_db: np.ndarray | None = None

        self.coords = _make_coords(self.grid_size)

        self._load_data()



    def _required_paths(self) -> list[Path]:

        return [self.data_dir / 'neff_775.mat', self.data_dir / 'neff_1550.mat']



    def _load_data(self) -> None:

        missing = [p for p in self._required_paths() if not p.exists()]

        if missing:

            if self.allow_synthetic:

                self._generate_synthetic_db()

                return

            missing_text = ', '.join((str(p) for p in missing))

            raise FileNotFoundError(f'Missing required FDE data files: {missing_text}')

        mat_775 = sio.loadmat(self.data_dir / 'neff_775.mat')

        mat_1550 = sio.loadmat(self.data_dir / 'neff_1550.mat')

        profiles_path = self.data_dir / 'fde_profiles_128x128.safetensors'

        if profiles_path.exists():

            from safetensors.numpy import load_file

            self.profiles_db = load_file(str(profiles_path))['profiles']

        else:

            self.profiles_db = None

        w_vals = _mat_key(mat_775, 'w', 'widths').reshape(-1) * 1000000000.0

        h_vals = _mat_key(mat_775, 'h', 'heights').reshape(-1) * 1000000000.0

        neff_775 = mat_775['neff']

        neff_1550 = mat_1550['neff']

        guided_775 = mat_775.get('guided_mask', np.isfinite(neff_775)).astype(bool)

        guided_1550 = mat_1550.get('guided_mask', np.isfinite(neff_1550)).astype(bool)

        if self.profiles_db is not None:

            if self.profiles_db.shape[:3] != (len(w_vals), len(h_vals), 2):

                raise ValueError(f'Profile tensor shape does not match FDE tables: {self.profiles_db.shape[:3]} vs {(len(w_vals), len(h_vals), 2)}')

        for i, w_nm in enumerate(w_vals):

            for j, h_nm in enumerate(h_vals):

                if self.pump_mode >= neff_775.shape[2] or self.signal_mode >= neff_1550.shape[2]:

                    continue

                n_p = float(np.real(neff_775[i, j, self.pump_mode]))

                n_s = float(np.real(neff_1550[i, j, self.signal_mode]))

                valid = np.isfinite(n_p) and np.isfinite(n_s) and bool(guided_775[i, j, self.pump_mode]) and bool(guided_1550[i, j, self.signal_mode])

                if self.profiles_db is not None:

                    valid = valid and np.isfinite(self.profiles_db[i, j, 0]).all() and np.isfinite(self.profiles_db[i, j, 1]).all() and (np.max(np.abs(self.profiles_db[i, j, 0])) > 1e-08) and (np.max(np.abs(self.profiles_db[i, j, 1])) > 1e-08)

                if not valid:

                    continue

                pump_idx = self._append_sample(i, j, float(w_nm), float(h_nm), 775.0, 1.0, n_p, 0)

                signal_idx = self._append_sample(i, j, float(w_nm), float(h_nm), 1550.0, 0.0, n_s, 1)

                self.pairs.append((pump_idx, signal_idx))

        if not self.samples:

            raise RuntimeError('No valid paired FDE samples were found after data audit.')



    def _append_sample(self, i: int, j: int, w_nm: float, h_nm: float, wl_nm: float, pol_flag: float, n_eff: float, wl_idx: int) -> int:

        geom_raw = [w_nm, h_nm, wl_nm, pol_flag, 1.0, float(i), float(j)]

        sample = {'geom_raw': geom_raw, 'geom_norm': [w_nm / 1000.0, h_nm / 1000.0, wl_nm / 775.0, pol_flag, 1.0], 'n_eff': n_eff, 'ij': (i, j), 'wl_idx': wl_idx}

        self.samples.append(sample)

        self.geometries.append(geom_raw)

        self.indices.append(n_eff)

        return len(self.samples) - 1



    def _generate_synthetic_db(self) -> None:

        for w_nm in np.linspace(100.0, 1000.0, 10):

            for h_nm in np.linspace(100.0, 1000.0, 10):

                n_p = 1.5 + 0.08 * (w_nm / 1000.0) + 0.05 * (h_nm / 1000.0)

                n_s = 1.5 + 0.05 * (w_nm / 1000.0) + 0.04 * (h_nm / 1000.0)

                pump_idx = self._append_sample(-1, -1, float(w_nm), float(h_nm), 775.0, 1.0, n_p, 0)

                signal_idx = self._append_sample(-1, -1, float(w_nm), float(h_nm), 1550.0, 0.0, n_s, 1)

                self.pairs.append((pump_idx, signal_idx))



    def __len__(self) -> int:

        return len(self.samples)



    def _profile_for(self, sample: dict) -> np.ndarray:

        if self.profiles_db is None:

            return self._synthetic_profile(sample)

        i, j = sample['ij']

        profile_128 = self.profiles_db[i, j, sample['wl_idx']]

        if self.grid_size == 128:

            return profile_128.reshape(6, -1).astype(np.float32)

        if 128 % self.grid_size != 0:

            raise ValueError('grid_size must divide 128 for profile downsampling.')

        step = 128 // self.grid_size

        return profile_128[:, ::step, ::step].reshape(6, -1).astype(np.float32)



    def _synthetic_profile(self, sample: dict) -> np.ndarray:

        geom = sample['geom_raw']

        coords = self.coords

        w_core = geom[0] / 100.0

        h_core = geom[1] / 100.0

        in_core = (np.abs(coords[:, 0]) <= w_core / 2.0) & (np.abs(coords[:, 1]) <= h_core / 2.0)

        mode_shape = np.zeros(coords.shape[0], dtype=np.float32)

        mode_shape[in_core] = np.cos(np.pi * coords[in_core, 0] / w_core) * np.cos(np.pi * coords[in_core, 1] / h_core)

        fields = np.zeros((6, coords.shape[0]), dtype=np.float32)

        if geom[3] == 1.0:

            fields[1] = mode_shape

            fields[5] = mode_shape

        else:

            fields[1] = mode_shape

            fields[5] = mode_shape

        return fields



    def __getitem__(self, idx: int) -> dict:

        sample = self.samples[idx]

        return {'geom': torch.tensor(sample['geom_norm'], dtype=torch.float32), 'n_ef': torch.tensor([sample['n_eff']], dtype=torch.float32), 'coords': torch.tensor(self.coords, dtype=torch.float32), 'fields': torch.tensor(self._profile_for(sample), dtype=torch.float32), 'sample_index': torch.tensor(idx, dtype=torch.long)}



class FDEWaveguidePairDataset(Dataset):



    def __init__(self, base_dataset: FDEWaveguideDataset):

        super().__init__()

        self.base_dataset = base_dataset

        self.pairs = base_dataset.pairs

        if not self.pairs:

            raise RuntimeError('The base dataset does not contain valid pump/signal pairs.')



    def __len__(self) -> int:

        return len(self.pairs)



    def __getitem__(self, idx: int) -> dict:

        pump_idx, signal_idx = self.pairs[idx]

        pump = self.base_dataset[pump_idx]

        signal = self.base_dataset[signal_idx]

        return {'geom': torch.stack([pump['geom'], signal['geom']], dim=0), 'n_ef': torch.stack([pump['n_ef'], signal['n_ef']], dim=0), 'coords': torch.stack([pump['coords'], signal['coords']], dim=0), 'fields': torch.stack([pump['fields'], signal['fields']], dim=0), 'sample_index': torch.tensor([pump_idx, signal_idx], dtype=torch.long)}

