# NanoPhotoNet-MPM

[![License: CC BY-NC 4.0](https://img.shields.io/badge/License-CC_BY--NC_4.0-lightgrey.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Code DOI (Forthcoming)](https://img.shields.io/badge/Code%20DOI-10.5281%2Fzenodo.18653064%20(forthcoming)-blue.svg)](https://github.com/iabdul-aal/NanoPhotoNet-MPM)
[![Dataset DOI](https://img.shields.io/badge/Dataset%20DOI-10.57967%2Fhf%2F9066-orange.svg)](https://doi.org/10.57967/hf/9066)
[![Model DOI](https://img.shields.io/badge/Model%20DOI-10.57967%2Fhf%2F9068-orange.svg)](https://doi.org/10.57967/hf/9068)

> **Copyright © 2026 Islam I. Abdulaal and Omar A. M. Abdelraouf.**
> Code, dataset artifacts, and model checkpoints are released under the [CC BY-NC 4.0 License](LICENSE).
> **Paper:** forthcoming (under review).

**NanoPhotoNet-MPM** is a physics-informed neural surrogate for inverse design of modal phase-matched Spontaneous Parametric Down-Conversion (SPDC) in monoclinic $\mathrm{NbOCl}_2$ ridge waveguides.

The framework integrates:

1. A transverse mode solver, **EigenmodeDeepONet**, conditioned on waveguide geometry and polarization.
2. A deterministic physics conversion layer for modal overlap integrals and phase mismatch.
3. A longitudinal propagator, **CWE-PINN**, for classical coupled-wave equations under linear propagation losses.
4. A genetic search loop for inverse waveguide design.

---

## Distribution Map

Each public artifact has one source of truth:

| Artifact | Location | DOI | Contents |
| :--- | :--- | :--- | :--- |
| Code | This repository | [10.5281/zenodo.18653064](https://github.com/iabdul-aal/NanoPhotoNet-MPM) (forthcoming) | Training, preprocessing, physics utilities, and optimization code |
| Dataset | Hugging Face Dataset | [10.57967/hf/9066](https://doi.org/10.57967/hf/9066) | FDE tables, measured index files, raw modal profiles, and consolidated field tensors |
| Model | Hugging Face Model | [10.57967/hf/9068](https://doi.org/10.57967/hf/9068) | Inference-ready checkpoints and deployment script |

Weights and data are not stored in this GitHub repository. Use the DOI links above to retrieve those assets.

---

## Technical Architecture

```mermaid
graph TD
    subgraph Inputs ["Inputs"]
        G["Geometry: w, h"] --> TM["Transverse Solver: EigenmodeDeepONet"]
        C["Coordinates: x, y"] --> TM
        W["Wavelengths: lambda_p, lambda_s"] --> TM
    end

    subgraph Transverse_Module ["Transverse Module: Stage 1"]
        TM --> |"Predicts"| F["Vector Fields: E_q"]
        TM --> |"Predicts"| N["Effective Index: n_eff"]
    end

    subgraph Physics_Processing ["Physics Conversion Layer"]
        F --> |"Coupling Integral"| K["Overlap Proxy: K"]
        N --> |"Dispersion Relation"| DB["Phase Mismatch: Delta beta"]
    end

    subgraph Longitudinal_Module ["Longitudinal Module: Stage 2"]
        K --> Prop["Longitudinal Propagator: CWE-PINN"]
        DB --> Prop
        Loss["Propagation Loss: alpha"] --> Prop
        Prop --> |"Integrates"| Env["Envelopes: A_p, A_s, A_i"]
    end

    subgraph GA_Loop ["Inverse Design Loop"]
        Env --> |"Fitness Evaluation"| Fit["Optimization Cost"]
        Fit --> |"Selection and Mutation"| G
    end
```

---

## Mathematical Formulation

### Transverse Objective

The transverse solver is supervised by effective-index error and full-vector field profile losses:

$$ \mathcal{L}_{n_{\mathrm{eff}}} = \frac{1}{N_{\mathrm{data}}} \sum_{i=1}^{N_{\mathrm{data}}} \left| \hat{n}_{\mathrm{eff}}^{(i)} - n_{\mathrm{eff}}^{\mathrm{FDE},(i)} \right|^2 $$

$$ \mathcal{L}_{\mathrm{data}} = \mathcal{L}_{n_{\mathrm{eff}}} + \mathcal{L}_{\mathrm{wfield}} + \mathcal{L}_{\mathrm{mag\,ov}} + \mathcal{L}_{\mathrm{vec\,ov}} $$

Here, $\mathcal{L}\_{\mathrm{wfield}}$ is a pixel-weighted MSE over high energy-density regions, $\mathcal{L}\_{\mathrm{mag\,ov}}$ is the magnitude-based modal-overlap penalty, and $\mathcal{L}\_{\mathrm{vec\,ov}}$ is the signed full-vector overlap penalty.

### Longitudinal Objective

The longitudinal propagator solves the classical coupled-wave equations under propagation loss $\alpha_j$:

$$ \mathcal{R}_j(z) = \frac{d\hat{A}_j}{dz} + \frac{\alpha_j}{2}\hat{A}_j - iK\,\mathcal{N}_j(z) $$

$$ \mathcal{L}_{\mathrm{Stage\,2}} = \mathcal{L}_{\mathrm{RK4}} + \lambda_{\mathrm{CWE}}\mathcal{L}_{\mathrm{CWE}} + \lambda_{\mathrm{IC}}\mathcal{L}_{\mathrm{IC}} $$

Here, $\mathcal{L}\_{\mathrm{CWE}}$ is the PDE residual loss and $\mathcal{L}\_{\mathrm{IC}}$ enforces the hard initial boundary conditions.

---

## Repository Layout

```text
.
├── training/
│   ├── dataset.py       # FDE dataset loaders
│   ├── generation.py    # Lumerical FDE session builder and profile extraction
│   ├── models.py        # EigenmodeDeepONet, CWE-PINN, and unified model definitions
│   ├── optimize.py      # Genetic algorithm inverse-design search
│   ├── physics.py       # Coupling integrals, mismatch, and Helmholtz residuals
│   ├── preprocess.py    # FDE profile consolidation
│   └── train.py         # Two-stage physics-informed training pipeline
├── CITATION.cff         # Citation metadata for the code archive
├── LICENSE              # CC BY-NC 4.0 License
├── pyproject.toml       # Python package metadata
└── requirements.txt     # Runtime dependencies
```

---

## Getting Started

### 1. Install

```bash
git clone https://github.com/iabdul-aal/NanoPhotoNet-MPM.git
cd NanoPhotoNet-MPM
pip install -r requirements.txt
```

### 2. Download Dataset Files

Download the dataset from [DOI 10.57967/hf/9066](https://doi.org/10.57967/hf/9066) and place the files under `data/`:

```text
data/
├── NbOCl2x-measured-index.txt
├── SiO2-measured-index.txt
├── fde_profiles_128x128.safetensors
├── fde_profiles_mask.safetensors
├── neff_1550.mat
├── neff_775.mat
└── profiles/
```

### 3. Download Model Checkpoints

Download the model artifacts from [DOI 10.57967/hf/9068](https://doi.org/10.57967/hf/9068) and place inference checkpoints under `checkpoints/`.

### 4. Train

```bash
python training/train.py --epochs 100 --batch-size 8 --grid-size 64
```

### 5. Optimize

```bash
python training/optimize.py
```

---

## Verification Results

| Metric | Value | Notes |
| :--- | :--- | :--- |
| Effective-index MAE | $1.43 \times 10^{-3}$ | Across 140 paired target-mode samples |
| Zero-mismatch design point | $w = 693.49\,\mathrm{nm}$, $h = 200.00\,\mathrm{nm}$ | Continuous model phase-matching zero |
| Width tolerance FWHM | $0.191\,\mathrm{nm}$ | At interaction length $L = 5\,\mathrm{mm}$ |
| Pump-wavelength FWHM | $22.1\,\mathrm{nm}$ | Acceptance bandwidth |
| Nonlinear overlap proxy | $\kappa = 0.385$ | $d_{22}$-weighted spatial overlap |
| Field reconstruction overlap | Pump: 0.839, signal: 0.978 | Signed-vector overlap vs FDE |
| Stage 2 validation loss | RK4: $9.37 \times 10^{-10}$, CWE: $8.30 \times 10^{-8}$ | Reference solver and PDE residuals |
| HOM purity ceiling | $P = 0.1186$ | Degenerate purity without filtering |

------

## Citation

If NanoPhotoNet-MPM is useful in research, cite the available software, dataset, and model archives. The manuscript citation will be added when the paper is public.

### Software

```bibtex
@software{abdulaal2026nanophotonet_code,
  author    = {Islam I. Abdulaal and Omar A. M. Abdelraouf},
  title     = {{NanoPhotoNet-MPM}: Physics-Informed Neural Surrogate Code},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.18653064},
  url       = {https://doi.org/10.5281/zenodo.18653064}
}
```

### Dataset

```bibtex
@misc{abdulaal2026nanophotonet_dataset,
  author    = {Islam I. Abdulaal},
  title     = {{NanoPhotoNet-MPM} Dataset},
  year      = {2026},
  publisher = {Hugging Face},
  doi       = {10.57967/hf/9066},
  url       = {https://doi.org/10.57967/hf/9066}
}
```

### Model

```bibtex
@misc{abdulaal2026nanophotonet_model,
  author    = {Islam I. Abdulaal},
  title     = {{NanoPhotoNet-MPM} Model Checkpoints},
  year      = {2026},
  publisher = {Hugging Face},
  doi       = {10.57967/hf/9068},
  url       = {https://doi.org/10.57967/hf/9068}
}
```
