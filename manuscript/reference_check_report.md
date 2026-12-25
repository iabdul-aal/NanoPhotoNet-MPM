# Reference Verification Report — `references.bib`

Verified using Consensus academic search and live DOI/journal lookups.  
Total entries checked: 72 | Issues found: **11**

---

## 🔴 Category 1 — Likely Hallucinated (1 entry)

The title, journal, and page number do not correspond to any real publication by these authors.

---

### `Wight2020causal`

**As cited in .bib:**
```
title     = {Solving time-dependent partial differential equations with
             physics-informed neural networks},
author    = {Wight, C. L. and Zhao, P.},
journal   = {PeerJ Computer Science},
volume    = {6},
pages     = {e301},
year      = {2020}
```

**Verified reality:**  
The only paper by Wight & Zhao on PINNs is:

> Colby L. Wight and **Jia** Zhao (not "P."), "Solving Allen-Cahn and Cahn-Hilliard Equations using the Adaptive Physics Informed Neural Networks," *Communications in Computational Physics*, **29**(3):930–954, **2021**. DOI: 10.4208/cicp.OA-2020-0086

**Errors:**
| Field | In .bib | Correct |
|---|---|---|
| Title | "Solving time-dependent PDEs…" | "Solving Allen-Cahn and Cahn-Hilliard Equations…" |
| Co-author initial | Zhao, **P**. | Zhao, **J**. (Jia Zhao) |
| Journal | PeerJ Computer Science | Communications in Computational Physics |
| Volume / Pages | 6 / e301 | **29**(3) / 930–954 |
| Year | 2020 | 2021 |

> **Action:** Replace entirely with the correct entry.

---

## 🟠 Category 2 — Wrong Metadata (3 entries)

The paper exists but the DOI, volume, or page numbers are incorrect — sufficient to break any automated resolver or reader lookup.

---

### `Li2025`

**As cited in .bib:**
```
title   = {Down-Converted Photon Pairs in a High-{$Q$} Silicon Nitride
           Microresonator},
journal = {Nature},
year    = {2025},
volume  = {627},
pages   = {538--543},
doi     = {10.1038/s41586-025-07765-w}
```

**Verified reality:**

> Bohan Li et al., "Down-converted photon pairs in a high-Q silicon nitride microresonator," *Nature* **639**, 922–927 (2025). DOI: 10.1038/s41586-025-08662-3

**Errors:**
| Field | In .bib | Correct |
|---|---|---|
| DOI | 10.1038/s41586-025-**07765-w** | 10.1038/s41586-025-**08662-3** |
| Volume | 627 | **639** |
| Pages | 538–543 | **922–927** |

> **Action:** Update DOI, volume, and pages.

---

### `Wang2018`

**As cited in .bib:**
```
author    = {Wang, Jianwei and Sciarrino, Fabio and Laing, Anthony
             and Thompson, Mark G.},
title     = {Integrated photonic quantum technologies},
journal   = {Science},
volume    = {360},
number    = {6386},
pages     = {eaar7053},
year      = {2018},
doi       = {10.1126/science.aar7053}
```

**Verified reality:**  
DOI `10.1126/science.aar7053` resolves to a **completely different paper**:

> Jianwei Wang, S. Paesani, Y. Ding et al., "Multidimensional quantum entanglement with large-scale integrated optics," *Science* **360**, 285–291 (2018).

The paper titled "Integrated photonic quantum technologies" by Wang, Sciarrino, Laing, Thompson was published in a different journal entirely:

> Wang, Sciarrino, Laing, Thompson, "Integrated photonic quantum technologies," *Nature Photonics* **14**, 273–284 (2020). DOI: 10.1038/s41566-019-0532-1

**Errors:**
| Field | In .bib | Correct (for the given DOI) |
|---|---|---|
| Title | "Integrated photonic quantum technologies" | "Multidimensional quantum entanglement with large-scale integrated optics" |
| Pages | eaar7053 *(article ID misused as page)* | 285–291 |

> **Action:** Either (a) keep the DOI and fix the title/pages to match the Science paper, or (b) replace with the Nature Photonics 2020 review if that is the intended citation (and update journal, year, volume, pages, DOI accordingly).

---

### `Wang2022causal`

**As cited in .bib:**
```
title     = {Respecting causality in physics-informed neural networks},
author    = {Wang, S. and Sankaran, S. and Perdikaris, P.},
journal   = {Computer Methods in Applied Mechanics and Engineering},
volume    = {400},
pages     = {115555},
year      = {2022}
```

**Verified reality:**  
The arXiv preprint is from 2022, but the journal publication is:

> Sifan Wang, Shyam Sankaran, Paris Perdikaris, "Respecting causality for training physics-informed neural networks," *Comput. Methods Appl. Mech. Eng.* **421**, 116813 (2024). DOI: 10.1016/j.cma.2024.116813

**Errors:**
| Field | In .bib | Correct |
|---|---|---|
| Year | 2022 (arXiv date) | **2024** (journal date) |
| Volume | 400 | **421** |
| Pages | 115555 | **116813** |
| DOI | *(missing)* | 10.1016/j.cma.2024.116813 |

> **Action:** Update year, volume, pages, and add DOI.

---

## 🟡 Category 3 — Wrong Publication Year (1 entry)

The paper is real and the metadata is mostly correct, but the stated year is the preprint/submission date rather than the actual publication date.

---

### `Chen2019`

**As cited in .bib:**
```
author    = {Chen, Yuyao and Lu, Lu and Karniadakis, George E. and
             Dal Negro, Luca},
title     = {Physics-Informed Neural Networks for Inverse Problems in
             Nano-Optics and Metamaterials},
journal   = {Optics Express},
year      = {2019},
volume    = {28},
number    = {8},
pages     = {11618--11633},
doi       = {10.1364/OE.384875}
```

**Verified reality:**  
DOI, title, volume, and pages are all correct. However, the paper was submitted in December 2019 but **published in 2020** (Optics Express 28(8), April 2020).

> **Action:** Change `year = {2019}` to `year = {2020}`. Low severity — most citation managers resolve from the DOI anyway.

---

## 🔵 Category 4 — BibTeX Key–Year Mismatches (6 entries)

The citation key embeds a year that does not match the `year = {...}` field in the entry. This causes confusion when cross-referencing in text (e.g., "Wang 2020" appearing in the text but the actual paper being from 2022). Not a data integrity error, but a consistency issue to clean up.

| BibTeX Key | Key year | Entry `year =` | Notes |
|---|---|---|---|
| `WangNTK2020` | 2020 | 2022 | Preprint circulated 2020; published J. Comput. Phys. 2022 |
| `Guo2022` | 2022 | 2023 | Published *Nature* 613, Jan 2023; DOI suffix has 2022 |
| `Wu2022adaptive` | 2022 | 2023 | Accepted 2022; CMAME published 2023 |
| `Cao2024illcond` | 2024 | 2025 | Published J. Comput. Phys. 520, Jan 2025 |
| `Qi2025PIDON` | 2025 | 2024 | Published IEEE TMTT Dec 2024 |
| `Jiang2021PINN` | 2021 | 2022 | Published Laser & Photonics Reviews 2022 |

> **Action:** Rename keys to reflect the actual publication year (e.g., `WangNTK2022`, `Guo2023`, etc.) and update all in-text `\cite{}` calls accordingly.

---

## ✅ Verified Clean (selected high-risk entries)

The following entries were spot-checked and confirmed correct:

| BibTeX Key | Verdict |
|---|---|
| `Raissi2019` | ✅ J. Comput. Phys. 378, 686–707, DOI confirmed |
| `Lu2021DeepONet` | ✅ Nature Machine Intelligence 3, 218–229, 3700+ citations on Consensus |
| `Krishnapriyan2021` | ✅ NeurIPS 2021, 1100+ citations on Consensus |
| `NanoPhotoNetInverse2026` | ✅ Optics Communications 610, 133152 — found in live journal citations |
| `NanoPhotoNet2025` | ✅ DOI 10.1016/j.photonics.2025.101379 confirmed |
| `AbdelraoufReconfigurable2025` | ✅ DOI 10.1016/j.optlastec.2025.113517 confirmed |
| `Guo2022` (metadata) | ✅ Nature 613:53–59, DOI 10.1038/s41586-022-05393-7 confirmed (key year mismatch only) |

---

## Summary Table

| Severity | Count | Keys |
|---|---|---|
| 🔴 Hallucinated | 1 | `Wight2020causal` |
| 🟠 Wrong metadata | 3 | `Li2025`, `Wang2018`, `Wang2022causal` |
| 🟡 Wrong pub. year | 1 | `Chen2019` |
| 🔵 Key–year mismatch | 6 | `WangNTK2020`, `Guo2022`, `Wu2022adaptive`, `Cao2024illcond`, `Qi2025PIDON`, `Jiang2021PINN` |
| ✅ Clean | 61 | — |

---

*Verified June 2026 using Consensus academic search and direct DOI lookups via journal websites.*
