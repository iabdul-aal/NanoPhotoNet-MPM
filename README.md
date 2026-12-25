# NanoPhotoNet-MPM

Physics-informed neural surrogate framework (`EigenmodeDeepONet` + `CWE-PINN`) for inverse design of modal-phase-matched $\mathrm{NbOCl_2}$ biphoton quantum sources (SPDC: 775 nm -> 1550 nm + 1550 nm).

## Resources
- **Preprint:** [DOI: 10.20944/preprints202609.1239.v1](https://doi.org/10.20944/preprints202609.1239.v1)
- **Code Archive (Zenodo):** [DOI: 10.5281/zenodo.18653064](https://doi.org/10.5281/zenodo.18653064)
- **Model (HuggingFace):** [iabdul-aal/NanoPhotoNet-MPM](https://huggingface.co/iabdul-aal/NanoPhotoNet-MPM)
- **Dataset (HuggingFace):** [datasets/iabdul-aal/NanoPhotoNet-MPM](https://huggingface.co/datasets/iabdul-aal/NanoPhotoNet-MPM)

## Layout
- `training/`, `validation/`, `simulation/`, `configs/`, `scripts/`: code and Lumerical/FDE automation
- `manuscript/`
  - `01_Finals/`: final DOCX/PDF deliverables and cover letter
  - `02_Source/`: LaTeX source (`main.tex`, `supporting_information.tex`), `references.bib`, styles, sections
  - `03_Assets/`: figures, thumbnails, TOC graphic
  - `04_Bibliography_and_Audits/`: EndNote library (gitignored), RIS files, metric JSONs, audit reports
- `data/`, `checkpoints/`: local datasets and trained weights (gitignored; hosted on HuggingFace)
