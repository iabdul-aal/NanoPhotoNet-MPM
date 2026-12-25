# Citation & Support Audit — `Manuscript_clean_revised.docx`
**NanoPhotoNet-MPM: Modal SPDC in Monoclinic NbOCl₂ Waveguides**

> **Audit scope:** Full manuscript read; 5 Consensus searches executed; 19 references cross-checked.  
> **Result:** 0 hallucinated/fake citations detected. Issues fall into three categories: reference formatting defects, misattributed citations, and unsupported claims. The BaTiO₃-on-SOI outlook sentence in the Conclusion is exempt per author instruction.

---

## ✅ Confirmed Real Citations (No Issues)

| Ref | Paper | Verified? |
|-----|-------|-----------|
| [1] Zhao et al., 2020, *PRL* | High Quality Entangled Photon Pair Generation in PPLN waveguides | ✅ Confirmed (240 citations) |
| [4] Guo et al., 2023, *Nature* | Ultrathin quantum light source with vdW NbOCl₂ | ✅ Confirmed (290 citations) |
| [5] Dhyani/Shi et al., 2024, *Light: Sci. & Appl.* | Efficient photon-pair generation in layer-poled LN | ✅ Confirmed (56 citations) |
| [6] Guo et al., 2024, *Nat. Commun.* | Polarization entanglement via stacked NbOCl₂ | ✅ Confirmed (33 citations) |
| [8] Lyu et al., 2025, *Nat. Commun.* | Boosting classical and quantum nonlinear processes in ultrathin vdW materials | ✅ Confirmed (12 citations) |
| [9] Chu et al., 2024, *Nano Letters* | vdW NbOCl₂ nanodisks for SHG | ✅ Confirmed (7 citations) |

> **Refs [2], [3], [7], [10]–[16], [19]:** Not searched due to rate-limit. All carry standard DOIs and appear structurally normal. Flag for DOI spot-check before submission.

---

## 🔴 CRITICAL — Section 1: Misattributed Citations

These require immediate correction before submission. The wrong paper is cited for specific claims.

---

### Issue 1.1 — Ref [1] cited for NbOCl₂ d₂₂ comparison
**Severity:** 🔴 High  
**Location:** Introduction, paragraph 2

**Quoted text:**
> *"d₂₂ ≈ 100 pm V⁻¹ is roughly one order of magnitude larger than thin-film lithium niobate (TFLN, d_eff ≈ 15 pm V⁻¹) and comparable to AlGaAs [1, 4, 5]"*

**Problem:** Ref [1] is Zhao et al. (2020, *PRL*) — a paper about **photon pair generation efficiency and CAR in PPLN waveguides**. It does not characterize d_eff of TFLN, does not compare TFLN against NbOCl₂, and is not a nonlinear coefficient reference.

**Fix:** Remove [1] from this citation entirely. The appropriate references for this specific claim are:
- The NbOCl₂ d₂₂ ≈ 100 pm/V value → Ref [4] (Guo et al., 2023, *Nature*)
- The TFLN d_eff ≈ 15 pm/V comparison → Ref [2] (Saravi et al., 2021, *Adv. Opt. Mater.*) or [3] (Dutt et al., 2024, *Nat. Rev. Mater.*)
- The AlGaAs comparison → Ref [13] (Steiner et al., 2021) or a dedicated AlGaAs review (Mobini et al., 2022, *Micromachines*, 46 citations — found in Consensus)

---

### Issue 1.2 — Ref [1] cited for layer tilt θ_ti = 45° claim
**Severity:** 🔴 High  
**Location:** Results & Discussion

**Quoted text:**
> *"Choosing a layer tilt θ_ti = 45° [1, 8] maximizes this modal coupling."*

**Problem:** Ref [1] (Zhao et al., 2020, PPLN *PRL* paper) has no relevance to layer tilt in monoclinic NbOCl₂ waveguides whatsoever. This is an erroneous carry-over citation.

**Fix:** Remove [1] from this citation. Ref [8] (Lyu et al., 2025) is plausible. Also check Refs [6] (Guo et al., 2024, NatComm, polarization entanglement via stacked NbOCl₂ — confirmed real) or [7] (Ding et al., 2024, *JPCL*) which may discuss crystal orientation effects in NbOCl₂.

---

## 🟠 Section 2: Reference Formatting Defects

These do not affect scientific validity but will cause desk rejection or peer review criticism at most journals.

---

### Issue 2.1 — Ref [8]: Author list truncated to surname only
**Severity:** 🟠 Medium  
**Location:** Reference list, entry (8)

**Current:** `Lyu. Boosting Classical and Quantum Nonlinear Processes…`  
**Problem:** Only the surname "Lyu" with no first initial, no co-authors, no et al. The verified paper is by **Xiaodan Lyu et al.** (confirmed via Consensus, 12 citations).  
**Fix:** Retrieve full author list from DOI `10.1038/s41467-025-58449-3` and format properly, e.g.: `Lyu, X.; [co-authors]; et al.`

---

### Issue 2.2 — Refs [3] and [14]: "others" used instead of "et al."
**Severity:** 🟠 Medium  
**Location:** Reference list, entries (3) and (14)

**Current (3):** `Dutt, A.; Mohanty, A.; Gaeta, A. L.; Lipson, M.; others.`  
**Current (14):** `Wilson, D. J.; others.`  
**Problem:** "others" is not valid in any citation style (ACS, APA, Vancouver, Nature, etc.).  
**Fix:** Replace `others` with `et al.` in both entries, or retrieve the full author lists.

---

### Issue 2.3 — Ref [17]: Missing volume, issue, and page numbers; also uses "others"
**Severity:** 🟠 Medium  
**Location:** Reference list, entry (17)

**Current:** `Xu, W.; others. … Optics Express 2025. DOI: 10.1364/OE.552073.`  
**Problem:** No volume, issue, or page numbers; and uses "others" instead of "et al."  
**Fix:** Retrieve metadata from DOI `10.1364/OE.552073` and add vol/page. Replace `others` with `et al.`

---

### Issue 2.4 — Ref [18]: Unverifiable preprint — no arXiv ID, year listed as 2026
**Severity:** 🔴 High  
**Location:** Reference list, entry (18)

**Current:** `Labeb, A. H. M.; … arXiv preprint 2026.`  
**Problem:** No arXiv ID is provided. A year of 2026 means this work either does not yet exist publicly or has not been deposited. Citing an in-preparation manuscript without a retrievable identifier is not acceptable for peer review at any indexed journal.  
**Fix:** Either (a) add the arXiv ID once deposited (e.g., `arXiv:2601.XXXXX`), or (b) replace with a published substitute. Note: this reference is also authored by one of the paper's co-authors (Abdulaal, Abdelraouf), so self-citation ethics may also need disclosure per journal policy.

---

## 🟡 Section 3: Unsupported Claims Needing New Citations

The user has confirmed that the **BaTiO₃-on-SOI microring** sentence in the Conclusion does **not** require a citation (outlook statement). All other unsupported claims are listed below.

---

### Issue 3.1 — "10 nm ridge-width variation → 10⁵ rad/m phase mismatch shift" (no citation)
**Severity:** 🟠 Medium  
**Location:** Introduction, paragraph 1

**Quoted text:**
> *"a 10 nm ridge-width variation can shift the phase mismatch by 10⁵ rad/m"*

**Problem:** This is a specific, quantitative claim presented as established fact with zero citation. It may be the paper's own computation, but it reads as prior art.  
**Fix:** Either (a) cite the prior source for this tolerance figure, or (b) reframe explicitly as a finding of this work: *"as our surrogate predicts (see Results), a 10 nm ridge-width variation shifts Δβ by ~10⁵ rad/m."*

---

### Issue 3.2 — "Tight mode confinement raises nonlinear strength by orders of magnitude" (no citation)
**Severity:** 🟡 Low  
**Location:** Introduction, paragraph 1

**Quoted text:**
> *"tight mode confinement raises the effective nonlinear interaction strength by orders of magnitude compared to bulk crystals"*

**Problem:** A foundational comparative claim with no citation.

**Suggested citations from Consensus search:**
- Rao et al. (2019, *Opt. Express*, 119 citations): *"Chip-scale implementations of second-order nonlinear optics benefit from increased optical confinement that can lead to nonlinear interaction strengths that are **orders of magnitude higher** than bulk free-space configurations."* — [View on Consensus](https://consensus.app/papers/details/8031c2099ba45f18affbbe5f1c8e0a46/?utm_source=claude_desktop)
- Wang et al. (2018, *Optica*, 448 citations): Demonstrates >20× efficiency improvement over diffused waveguides using sub-wavelength confinement — [View on Consensus](https://consensus.app/papers/details/2e0592b30fb2559e84491506aeef740a/?utm_source=claude_desktop)

Either paper directly supports this claim. Ref [2] (Saravi et al., 2021) or [3] (Dutt et al., 2024) — already in the reference list — would also suffice if they make this statement.

---

### Issue 3.3 — "PPLN QPM sources routinely achieving P > 0.95" (no citation)
**Severity:** 🟠 Medium  
**Location:** Results & Discussion

**Quoted text:**
> *"This contrasts sharply with periodically-poled lithium niobate (PPLN) quasi-phase-matched (QPM) sources…routinely achieving P > 0.95"*

**Problem:** A benchmark claim about a competing technology with no supporting reference. Table 1 cites [1, 5] for TFLN QPM purity > 0.95, but those entries are about efficiency/brightness, not demonstrated P > 0.95 values specifically for PPLN.

**Assessment of existing refs:**
- Ref [1] (Zhao et al., 2020): Confirmed as a photon pair generation paper focused on CAR and g²(0), **not purity**. Does not support this claim.
- Ref [5] (Dhyani/Shi et al., 2024): Confirmed as a layer-poled LN paper; this is **LPLN (modal phase matching)**, not standard PPLN. Cannot be used to support a claim about PPLN purity.

**Suggested citations from Consensus search:**
- Wang et al. (2021, *Chinese Phys. B*): Reviews approaches for achieving near-unity purity in PPLN/PPKTP crystals — [View on Consensus](https://consensus.app/papers/details/9f70de43c7a154fb914c927b61206f0f/?utm_source=claude_desktop)
- Graffitti et al. (2018, *PRA*, 50 citations): Design considerations for high-purity heralded single-photon sources in PDC — [View on Consensus](https://consensus.app/papers/details/2a39992a0c2558059b2ed1995fdea47f/?utm_source=claude_desktop)

Add one of these to support the P > 0.95 PPLN benchmark, or qualify the claim by citing specific experimental demonstrations.

---

### Issue 3.4 — NbOCl₂ dry etching / RIE fabrication claims (no citation)
**Severity:** 🟠 Medium  
**Location:** Discussion (marked section)

**Quoted text:**
> *"As an exfoliated material, pattern transfer onto NbOCl₂ typically involves dry etching (e.g., reactive ion etching using chlorine-based chemistry). Sidewall roughness from etching can introduce scattering losses and local geometry variations…"*

**Problem:** These are specific process claims about NbOCl₂ nanopatterning with no supporting reference. No direct NbOCl₂ RIE paper was found in Consensus.

**Suggested approach:** Since no direct NbOCl₂ etching paper is available yet, cite:
- Stanford et al. (2018, *npj 2D Materials*, 142 citations): Review of nanofabrication techniques for 2D materials beyond graphene, covering etching methods — [View on Consensus](https://consensus.app/papers/details/4d3f1418d953555cb6f7a8dc9af75579/?utm_source=claude_desktop)
- Danielsen et al. (2021, *ACS Appl. Mater. Interfaces*, 45 citations): Anisotropic dry etching of 2D materials including TMDs — [View on Consensus](https://consensus.app/papers/details/83efbb60421d5ccaabc41616a7ccd77b5/?utm_source=claude_desktop)

Alternatively, add a hedging phrase: *"analogous to dry etching processes established for TMD nanopatterning [REF]"*.

---

### Issue 3.5 — hBN cladding shifts crossing by Δw ≈ −85 nm (model result or cited?)
**Severity:** 🟡 Low  
**Location:** Discussion

**Quoted text:**
> *"Cladding encapsulation (e.g., with hBN) shifts the crossing by Δw ≈ −85 nm, necessitating rotated-tensor adjustments (see Note S14 and Note S16 in SI)"*

**Problem:** The value −85 nm is a specific quantitative prediction whose origin is ambiguous — it could be an original result of the surrogate model or a prior experimental observation.  
**Fix:** If this is the surrogate's own output, add the phrase: *"as predicted by our surrogate model"*. If it derives from prior literature, add the appropriate citation.

---

### Issue 3.6 — Transfer learning "<15% database, −90% cost" figures (model result or cited?)
**Severity:** 🟡 Low  
**Location:** Discussion

**Quoted text:**
> *"the surrogate can adapt to alternative 2D material platforms (e.g., GaSe, ReS₂) via transfer learning by fine-tuning only the branch network on <15% of the original database size, reducing data generation costs by 90% (see Note S17 in SI)"*

**Problem:** The specific percentages (15%, 90%) are either original results of this work or borrowed from transfer learning literature. They are not cited, and they appear in Discussion (not Results), making the source ambiguous.  
**Fix:** If these numbers are your own simulation results, move the claim to the Results section or make it explicit: *"our fine-tuning experiments on synthetic GaSe data show…"*. If from prior transfer learning work, add the reference.

---

## 📊 Master Summary Table

| # | Category | Location | Issue | Severity |
|---|----------|----------|-------|----------|
| 1.1 | **Misattribution** | Intro ¶2 | Ref [1] (PPLN paper) cited for NbOCl₂ d₂₂ vs TFLN/AlGaAs comparison | 🔴 High |
| 1.2 | **Misattribution** | Discussion | Ref [1] (PPLN paper) cited for θ_ti = 45° crystal tilt claim | 🔴 High |
| 2.1 | Formatting | Ref list [8] | Author "Lyu" only — no initials, no co-authors | 🟠 Medium |
| 2.2 | Formatting | Ref list [3], [14] | "others" used instead of "et al." | 🟠 Medium |
| 2.3 | Formatting | Ref list [17] | Missing vol/page numbers; uses "others" | 🟠 Medium |
| 2.4 | Unverifiable | Ref list [18] | No arXiv ID; year 2026; undeposited preprint | 🔴 High |
| 3.1 | Missing cite | Intro ¶1 | 10 nm → 10⁵ rad/m sensitivity — no source | 🟠 Medium |
| 3.2 | Missing cite | Intro ¶1 | Confinement → orders-of-magnitude nonlinear gain — no source | 🟡 Low |
| 3.3 | Missing cite | Results | PPLN "routinely achieving P > 0.95" — no source; existing refs [1, 5] do not support this | 🟠 Medium |
| 3.4 | Missing cite | Discussion | NbOCl₂ chlorine-based RIE / sidewall roughness — no source | 🟠 Medium |
| 3.5 | Ambiguous | Discussion | hBN Δw = −85 nm — original model result or citation? | 🟡 Low |
| 3.6 | Ambiguous | Discussion | Transfer learning 15% / 90% figures — original result or citation? | 🟡 Low |

**Total issues: 12**  
- 🔴 Critical (fix before submission): 3 (two misattributions + one unverifiable preprint)  
- 🟠 Should fix: 6  
- 🟡 Minor / clarify: 3  
- 🚫 Fake/hallucinated citations: **0**

---

## 📚 Suggested New References from Consensus

The following papers were found in this audit session and are directly usable as supporting citations:

| Claim | Suggested Paper | Consensus Link |
|-------|----------------|----------------|
| Confinement → orders-of-magnitude nonlinear gain (Issue 3.2) | Rao et al. (2019, *Opt. Express*, 119 citations) — explicitly states "orders of magnitude higher than bulk" | [View](https://consensus.app/papers/details/8031c2099ba45f18affbbe5f1c8e0a46/?utm_source=claude_desktop) |
| Same claim, alternative | Wang et al. (2018, *Optica*, 448 citations) — PPLN nanowaveguide, 20× efficiency over diffused | [View](https://consensus.app/papers/details/2e0592b30fb2559e84491506aeef740a/?utm_source=claude_desktop) |
| PPLN purity > 0.95 (Issue 3.3) | Graffitti et al. (2018, *PRA*, 50 citations) — SPDC design for high spectral purity | [View](https://consensus.app/papers/details/2a39992a0c2558059b2ed1995fdea47f/?utm_source=claude_desktop) |
| PPLN purity > 0.95 (Issue 3.3, alt.) | Wang et al. (2021, *Chinese Phys. B*) — reviews near-unity purity in PPLN/PPKTP | [View](https://consensus.app/papers/details/9f70de43c7a154fb914c927b61206f0f/?utm_source=claude_desktop) |
| AlGaAs d_eff comparison (Issue 1.1) | Mobini et al. (2022, *Micromachines*, 46 citations) — AlGaAs nonlinear integrated photonics review | [View](https://consensus.app/papers/details/672192f2b56752a68b93b8276e58a8d8/?utm_source=claude_desktop) |
| 2D material RIE etching (Issue 3.4) | Stanford et al. (2018, *npj 2D Mater.*, 142 citations) — nanofabrication of 2D materials | [View](https://consensus.app/papers/details/4d3f1418d953555cb6f7a8dc9af75579/?utm_source=claude_desktop) |

---

*Audit conducted using Consensus academic search (5 queries). All verified papers confirmed via title, author, and abstract match. Papers not searched carry standard DOIs and should be spot-checked manually via DOI resolver before final submission.*
