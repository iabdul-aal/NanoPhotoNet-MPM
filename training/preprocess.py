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

import os

import numpy as np

import scipy.io as sio

from scipy.interpolate import RegularGridInterpolator



def main():

    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data'))

    profiles_dir = os.path.join(data_dir, 'profiles')

    grid_size = 128

    x_m = np.linspace(-30.0, 30.0, grid_size) * 1e-07

    y_m = np.linspace(-20.0, 20.0, grid_size) * 1e-07

    xx_m, yy_m = np.meshgrid(x_m, y_m)

    coords_m = np.stack([yy_m, xx_m], axis=-1)

    dx = 6e-06 / (grid_size - 1)

    dy = 4e-06 / (grid_size - 1)

    fields_db = np.zeros((10, 10, 2, 6, grid_size, grid_size), dtype=np.float32)

    mask_db = np.zeros((10, 10), dtype=bool)

    

    print('Starting preprocessing of FDE waveguide profiles...')

    for i in range(10):

        w_nm = (i + 1) * 100

        for j in range(10):

            h_nm = (j + 1) * 100

            subdir = f'w{w_nm}nm_h{h_nm}nm'

            p_file = f'profile_w{w_nm}nm_h{h_nm}nm_wl775nm_m5.mat'

            s_file = f'profile_w{w_nm}nm_h{h_nm}nm_wl1550nm_m1.mat'

            p_path = os.path.join(profiles_dir, subdir, p_file)

            s_path = os.path.join(profiles_dir, subdir, s_file)

            if os.path.exists(p_path) and os.path.exists(s_path):

                try:

                    p_mat = sio.loadmat(p_path)

                    s_mat = sio.loadmat(s_path)

                    for wl_idx, mat in enumerate([p_mat, s_mat]):

                        y_coord = mat['y'][0]

                        z_coord = mat['z'][0]

                        Ex = mat['ex']

                        Ey = mat['ey']

                        Ez = mat['ez']

                        Hx = mat['hx']

                        Hy = mat['hy']

                        Hz = mat['hz']

                        

                        Ex_interp = RegularGridInterpolator((y_coord, z_coord), Ex, bounds_error=False, fill_value=0.0)(coords_m)

                        Ey_interp = RegularGridInterpolator((y_coord, z_coord), Ey, bounds_error=False, fill_value=0.0)(coords_m)

                        Ez_interp = RegularGridInterpolator((y_coord, z_coord), Ez, bounds_error=False, fill_value=0.0)(coords_m)

                        Hx_interp = RegularGridInterpolator((y_coord, z_coord), Hx, bounds_error=False, fill_value=0.0)(coords_m)

                        Hy_interp = RegularGridInterpolator((y_coord, z_coord), Hy, bounds_error=False, fill_value=0.0)(coords_m)

                        Hz_interp = RegularGridInterpolator((y_coord, z_coord), Hz, bounds_error=False, fill_value=0.0)(coords_m)

                        

                        emag = np.sqrt(np.abs(Ex_interp) ** 2 + np.abs(Ey_interp) ** 2 + np.abs(Ez_interp) ** 2)

                        norm_factor = np.max(emag)

                        if norm_factor < 1e-12:

                            norm_factor = 1e-12

                        hmag = np.sqrt(np.abs(Hx_interp) ** 2 + np.abs(Hy_interp) ** 2 + np.abs(Hz_interp) ** 2)

                        norm_factor_h = np.max(hmag)

                        if norm_factor_h < 1e-12:

                            norm_factor_h = 1e-12

                            

                        fields_db[i, j, wl_idx, 0] = np.real(Ex_interp / norm_factor)

                        fields_db[i, j, wl_idx, 1] = np.real(Ey_interp / norm_factor)

                        fields_db[i, j, wl_idx, 2] = np.real(Ez_interp / norm_factor)

                        fields_db[i, j, wl_idx, 3] = np.real(Hx_interp / norm_factor_h)

                        fields_db[i, j, wl_idx, 4] = np.real(Hy_interp / norm_factor_h)

                        fields_db[i, j, wl_idx, 5] = np.real(Hz_interp / norm_factor_h)

                    mask_db[i, j] = True

                except Exception as e:

                    print(f'Error processing w={w_nm}, h={h_nm}: {e}')

                    

    num_valid = np.sum(mask_db)

    print(f'Preprocessing complete. Valid geometries: {num_valid}/100')

    from safetensors.numpy import save_file

    save_file({'profiles': fields_db}, os.path.join(data_dir, 'fde_profiles_128x128.safetensors'))

    save_file({'mask': mask_db}, os.path.join(data_dir, 'fde_profiles_mask.safetensors'))

    print('Files saved: fde_profiles_128x128.safetensors and fde_profiles_mask.safetensors')



if __name__ == '__main__':

    main()

