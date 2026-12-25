# NanoPhotoNet-MPM

Physics-informed neural surrogate framework for inverse design of integrated modal-phase-matched $\mathrm{NbOCl_2}$ biphoton quantum sources (SPDC at $775\text{ nm} \to 1550\text{ nm} + 1550\text{ nm}$).

Combines an **EigenmodeDeepONet** transverse eigensolver with a **CWE-PINN** longitudinal propagator for fast, wave-equation-constrained waveguide screening and optimization.

## Resources & Citations

- **Preprint:** [DOI: 10.20944/preprints202609.1239.v1](https://doi.org/10.20944/preprints202609.1239.v1)
- **Code Archive (Zenodo):** [DOI: 10.5281/zenodo.18653064](https://doi.org/10.5281/zenodo.18653064)
- **Model Checkpoints (HuggingFace):** [iabdul-aal/NanoPhotoNet-MPM](https://huggingface.co/iabdul-aal/NanoPhotoNet-MPM)
- **FDE Field Dataset (HuggingFace):** [datasets/iabdul-aal/NanoPhotoNet-MPM](https://huggingface.co/datasets/iabdul-aal/NanoPhotoNet-MPM)

## Repository Layout

- `training/`: latest dataset loader, model architectures (`models.py`), physics residuals (`physics.py`), preprocessing, training, generation, and inverse-design optimization
- `validation/`: evaluation, ablation, results generation, and supplementary figure pipelines
  - `validation/mpm_audits/`: dataset audit, Lumerical validation, and SPDC physics utilities integrated from the earlier NanoPhotoNet-MPM release
- `simulation/`: Lumerical / FDE waveguide setup and sweep automation scripts (measured optical indices included; heavy `.lms` project files gitignored)
- `configs/`: YAML default configuration
- `manuscript/`: LaTeX manuscript (`main.tex`), supporting information (`supporting_information.tex`), bibliography (`references.bib`), supplementary derivations, and audit reports
- `data/`, `checkpoints/`: local FDE dataset and trained PyTorch checkpoints (excluded from git; available on HuggingFace)

## Environment

See `pyproject.toml` and `requirements.txt` for Python dependencies (PyTorch, NumPy, SciPy, Matplotlib, h5py, safetensors).

## License

See `LICENSE` and `CITATION.cff` for licensing and citation metadata.
