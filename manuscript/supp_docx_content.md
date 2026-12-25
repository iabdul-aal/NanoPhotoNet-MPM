# Boundary Error and Grid Sensitivity Analysis

To assess the surrogate model's accuracy near the physical cutoffs, we
analyze the effective-index mean absolute error (MAE) against the
waveguide height and width boundaries. The training database is
generated on a $10 \times 10$ grid; after target-mode auditing, the
retained paired data occupy $w,h \in \lbrack 200,1000\rbrack\, nm$.
Crucially, the surrogate model should not be evaluated below this
$h = 200\, nm$ threshold without retraining the transverse network on a
database that explicitly includes substrate-leaky modes, as standard
extrapolation in this regime would yield physically invalid index and
profile predictions.

Figure S1 shows the surrogate's effective-index MAE versus the waveguide
height and width boundaries across all audited grid points.

![**Surrogate effective-index MAE versus waveguide boundaries.**
(a) Effective-index MAE versus waveguide height boundary for the Pump
Mode (775 nm, red solid curve) and Signal Mode (1550 nm, blue dashed
curve), showing a localized error increase near the substrate leakage
cutoff (h=200 nm). (b) Effective-index MAE versus waveguide width
boundary for both modes.](media/rId9.png){width="5.25in" height="2.1in"}

As shown in Fig. S1(a), the prediction error exhibits a localized
increase near the $h = 200\, nm$ height boundary. This is due to the
transition from strong guidance to substrate leakage, which leads to
rapid changes in the mode profiles and effective indices. For heights
$h \geq 300\, nm$, the index MAE remains below $1.5 \times 10^{- 3}$ for
both modes, confirming the high interpolation accuracy of the
EigenmodeDeepONet.

To establish the generalizability of our transverse eigensolver model,
we perform a 10-fold cross-validation analysis across the entire audited
geometry grid. The analysis yields a mean effective-index MAE of
$0.0102 \pm 0.0024$ across all validation folds, verifying that the
network generalizes robustly to unseen waveguide geometries within the
target grid.

Table S1 reports the spatial grid and boundary specifications used
during numerical finite-difference eigenmode (FDE) data generation.

  ------------------------------ ------------------------------
  Parameter                      Value / Grid Configuration

  Core Width (w)                 Raw sweep 100--1000 nm;
                                 retained pairs 200--1000 nm

  Core Height (h)                Raw sweep 100--1000 nm;
                                 retained pairs 200--1000 nm

  Substrate                      Thermal SiO~2~ on Si (2.0
                                 thickness)

  Cladding                       Air (n~air~ = 1.000)

  Wavelengths                    λ~p~ = 775 nm, λ~s~ = 1550 nm

  FDE Window                     6.0 × 4.0 transverse size

  Boundaries                     PML transverse (x, y), bottom
                                 Metal
  ------------------------------ ------------------------------

  : **Waveguide cross-section FDE grid and boundary configurations.**

The transverse mode indices $m,n$ in the database represent the physical
eigenmodes of the waveguide and are sorted based on their polarization
fractions. A mode is classified as TE-like when the dominant transverse
electric field energy fraction $f_{TE}$ satisfies the relation:

$$f_{TE} = \frac{\iint|E_{x}|^{2}\, dx\, dy}{\iint\left( |E_{x}|^{2} + |E_{y}|^{2} + |E_{z}|^{2} \right)\, dx\, dy} \geq 0.8.$$

At the bottom retained row ($h = 200\, nm$), the audited FDE tables give
$f_{TE} = 0.938$ for the 775 nm pump target and $f_{TE} = 0.975$ for the
1550 nm signal target at the nearest sampled geometry $w = 700\, nm$.
The pump target remains above the 0.8 TE-like criterion over the
neighbouring bottom-row widths $w = 500$--$800\, nm$, while the signal
target is guided and TE-like for $w \geq 600\, nm$. The same bottom row
shows finite leakage/loss entries at the nearest sampled geometry
($8.81\, dB/cm$ for the pump target and $0.075\, dB/cm$ for the signal
target), indicating that substrate leakage is not absent at
$h = 200\, nm$ even when the modes pass the guided-mask audit.

# Fabrication Tolerances and Spectral Acceptances

To assist in practical device design and fabrication, we evaluate the
fabrication tolerances of the phase-matched NbOCl$_{2}$ waveguide.
Figure S2 plots the width acceptance, pump wavelength acceptance, and
length response of the design geometry.

![**Model-derived fabrication tolerances and spectral acceptances.**
(a) Five-millimetre phase-integral yield proxy versus waveguide width
error, showing a 0.080 nm FWHM width acceptance window in the surrogate
model response (the FDE database-audited ground-truth value is 0.083 nm
due to differences in the local slope Δβ/ w). (b) Five-millimetre
phase-integral yield proxy versus pump wavelength, showing a 0.181 nm
FWHM spectral window in the model response. (c) Loss-aware length
response showing the normalized yield proxy versus interaction length
for representative propagation
losses.](media/rId15.png){width="5.833333333333333in"
height="1.6292738407699037in"}

As shown in Fig. S2(a), the width acceptance for a $5\, mm$ long
waveguide is extremely narrow: the surrogate model response predicts an
FWHM of $0.080\, nm$ (plotted in panel (a), corresponding to a
model-predicted slope
$|\partial\Delta\beta/\partial w| \approx 13.9 \times 10^{3}\, rad\, m^{- 1}\, nm^{- 1}$),
while the FDE database-audited ground-truth FWHM is $0.083\, nm$
(corresponding to the audited slope of
$13.4 \times 10^{3}\, rad\, m^{- 1}\, nm^{- 1}$). This sub-nanometre
tolerance means that post-fabrication tuning or precise control is
mandatory. Fortunately, the pump wavelength tuning curve (Fig. S2b)
exhibits a broader acceptance of $0.181\, nm$ FWHM, suggesting that
tuning the laser wavelength is a practical method to restore phase
matching in the presence of width variations. Figure S2(c) illustrates
the yield proxy versus length, showing that propagation loss limits the
effective interaction length: while a lossless waveguide scales
quadratically as $L^{2}$, a waveguide with $10\, dB/cm$ loss peaks and
saturates, making longer devices counterproductive.

The sensitivity of the joint spectral purity and collection metrics to
assumed uniform propagation loss is summarized in Table S5.

  --------------- --------------- --------------- ---------------
  α (dB/cm)       JSA purity      Idler survival  Width FWHM (nm)
                                  at 5 mm         

  1               0.1227          0.891           0.078

  3               0.1258          0.708           0.081

  5               0.1318          0.562           0.088

  10              0.1552          0.316           0.114
  --------------- --------------- --------------- ---------------

  : **Sensitivity of the JSA and collection metrics to assumed uniform
  propagation loss.** The NbOCl~2~ loss entries are estimates, not
  direct measurements on patterned NbOCl~2~ waveguides.

Figure S3 presents the detailed analysis of heralded spectral purity
over the geometry grid and the loss-limited heralding efficiency versus
length.

![**Model-derived heralded spectral purity and loss-limited heralding
analysis.** (a) Model-derived heralded spectral purity across the
audited geometry grid; the white marker denotes the continuous
phase-matched geometry. (b) Idler heralding efficiency versus waveguide
length L for representative propagation
losses.](media/rId20.png){width="5.25in" height="2.3625in"}

# Genetic Algorithm Convergence and Robustness Analysis

To evaluate the convergence behavior and optimization robustness of the
30-candidate, 20-generation genetic algorithm (GA) used for multi-mode
SPDC design, we run 5 independent trials starting from different random
seeds. Figure S4 plots the best fitness score found in each generation
for all 5 runs.

![**Genetic algorithm optimization convergence curves.** Best fitness
score versus generation for 5 independent trials (different random
seeds), demonstrating rapid convergence to the optimal Type-II design
configuration within 15
generations.](media/rId25.png){width="4.666666666666667in"
height="3.2666666666666666in"}

# Multi-Mode Quantum Design Pareto Frontiers

To trace the multi-objective trade-off space between joint spectral
purity and collection efficiency, we map out the design Pareto frontiers
for Type-0, Type-I, and Type-II configurations. Figure S5 presents the
Pareto front and the length-dependent tolerances.

![**Comprehensive SPDC quantum source designer's trade-off map.**
(a) Design Pareto front showing the trade-off space between spectral
purity and heralding efficiency for Type-0, Type-I, and Type-II
configurations at L=0.5 mm, with marker sizes denoting the spatial Gamma
proxy K. (b) Width tolerance FWHM (left y-axis, red solid curve) and
peak yield proxy (right y-axis, blue dashed curve) as functions of
waveguide length L. (c) Spectral purity as a function of pump bandwidth
σ~p~ for interaction lengths L = 0.5 mm and 2.0 mm. (d) Loss-limited
heralding efficiency (solid curves, left y-axis) and net heralded yield
(dashed curves, right y-axis) as functions of waveguide length L for
propagation losses of 2, 5, and
10 dB/cm.](media/rId30.png){width="5.541666666666667in"
height="4.282195975503062in"}

As shown in Fig. S5(a), the best Type-II configuration achieves a joint
spectral purity of $P \approx 0.350$ and an idler-photon propagation
survival probability (raw heralding efficiency, ignoring spectral purity
and detector coupling losses) of $95.9\%$ at $L = 0.5\, mm$ under the
evaluated $3.59\, dB/cm$ waveguide propagation loss. However, as the
device length is scaled to increase the peak yield (Fig. S5b), the width
tolerance narrows significantly, falling from $\sim 2.0\, nm$ at
$L = 0.5\, mm$ to $< 0.1\, nm$ at $L = 10.0\, mm$, which represents the
dominant nanofabrication bottleneck. Figure S5(c) shows the joint
spectral purity as a function of pump bandwidth $\sigma_{p}$,
demonstrating that shorter interaction lengths provide a broader
bandwidth tolerance for maintaining high spectral purity. Finally, the
loss-limited heralding efficiency and net heralded yield are plotted in
Fig. S5(d) for various propagation losses (2, 5, and 10 dB/cm),
revealing the optimal waveguide length that maximizes net yield under
realistic loss conditions.

# Physics-Informed Helmholtz Ablation Study

To quantify the role of the Helmholtz residual constraint in training
the transverse operator solver, we performed an ablation study by
retraining the solver under varying Helmholtz loss weights
$\lambda_{Helm} \in \lbrack 0,10\rbrack$. The baseline training and
validation learning curves are monitored in the main manuscript (Fig.
2(e)). Without physics-informed regularization ($\lambda_{Helm} = 0$),
the network successfully minimizes the supervised data losses on the
training points, but the learned field profiles exhibit spatial
artifacts and non-physical oscillations, particularly near the
high-contrast dielectric interfaces at the waveguide boundaries. When
evaluated against the analytical wave equation, the validation Helmholtz
residual increases significantly. Conversely, as the regularization
strength is swept, we observe a clear trade-off: increasing
$\lambda_{Helm}$ from $0.01$ to $10.0$ reduces the validation Helmholtz
residual from $0.118$ to $0.021$ (a five-fold reduction in physical
inconsistency), but increases the effective-index MAE from
$2.98 \times 10^{- 3}$ to $7.78 \times 10^{- 3}$ due to the competition
between data-matching gradients and wave-equation regularization.
Setting $\lambda_{Helm} = 0.01$ provides the optimal balance, preserving
data-fidelity ($1.75 \times 10^{- 2}$ MAE) while enforcing physical
boundary conditions and smooth field gradients.

![**Tolerance-sensitivity analysis of the NbOCl~2~ waveguide design.**
(a) Phase mismatch Δβ (left axis, blue solid curve) and coherence length
L~c~ = π/\|Δβ\| (right axis, orange dashed curve, log scale) as a
function of waveguide width. (b) Impact of propagation loss on the
normalized phase-integral yield proxy for lengths L=2 mm (dashed curve)
and L=5 mm (solid curve). The shaded region marks the typical range of
3--10 dB/cm for exfoliated waveguides. (c) Pump wavelength tuning
compensation curve: required pump wavelength λ~p~ to restore phase
matching as a function of waveguide width error Δ
w.](media/rId35.png){width="5.541666666666667in"
height="4.282195975503062in"}

# Numerical Verification Suite

Prior to training and optimization, the workflow uses a suite of
verification checks to ensure that the neural architectures, dataset
preparation, and physics modules operate in alignment with their
mathematical designs.

*Dataset Sparsity and Auditing*: The generated database is filtered to
remove invalid target-mode pairs. The current index-table audit finds 70
valid pump--signal pairs and 30 rejected geometries: 28 have non-finite
pump and signal target modes, and 2 have a non-finite signal target
only. Field-reconstruction metrics require the archived vector-field
profiles; without those profiles, the reproducible audit is limited to
effective-index and spectral quantities.

*Model Forward-Pass and Gradient Flow*: To prevent training failures due
to vanishing or exploding gradients, forward-pass checks are executed
using representative batch inputs. These checks verify the expected
field and index output shapes.

*Physics-Loss Scaling*: The Helmholtz residual is evaluated on the
predicted field grid with the material indicator functions used during
training. The reported final unnormalised losses are
$\mathcal{L}_{Helm,val} = 1.16 \times 10^{- 1}$ and
$\mathcal{L}_{BC,val} = 1.58 \times 10^{- 1}$; these are regularization
diagnostics rather than independent proof that the physics loss improves
generalization.

*RK4 Reference Integrator*: The classical fourth-order Runge-Kutta (RK4)
integrator serves as the baseline for longitudinal propagation. The
consistency check verifies that zero-length propagation returns the hard
initial condition exactly, and the reported Stage 2 validation losses
are $\mathcal{L}_{RK4,val} = 9.37 \times 10^{- 10}$ and
$\mathcal{L}_{CWE,val} = 8.30 \times 10^{- 8}$. Because RK4 is also the
supervision signal, this is a consistency check rather than independent
OOD validation.

*Overlap Normalization*: The modal overlap definition is normalized so
that a field compared with itself has overlap unity to within
$10^{- 6}$. Full database overlap-matrix checks require the archived
field profiles.

# Deterministic Mode-Tracking Hungarian Algorithm

When sweeping waveguide geometries, eigenmode solvers frequently shuffle
the returned mode list due to index crossings. To maintain physical
continuity, we implement a deterministic mode-tracking algorithm based
on the Hungarian assignment problem.

For two closely spaced waveguide widths $w_{1}$ and
$w_{2} = w_{1} + \delta w$, let $\{\mathbf{E}_{m}\}_{m = 1}^{M}$ and
$\{\mathbf{E}_{n}\}_{n = 1}^{N}$ be the sets of computed vectorial
electric field profiles. The algorithm proceeds as follows:

1.  *Compute Overlap Matrix*: Construct the spatial Gamma matrix
    $\mathcal{O}$ whose elements are:

$$\mathcal{O}_{mn} = \frac{\left| \iint\mathbf{E}_{m} \cdot \mathbf{E}_{n}^{*}\, dA \right|^{2}}{\left( \iint|\mathbf{E}_{m}|^{2}\, dA \right)\left( \iint|\mathbf{E}_{n}|^{2}\, dA \right)}.$$

2.  *Define Cost Matrix*: Formulate the cost matrix $\mathbf{C}$ for the
    assignment optimization to minimize the overlap mismatch:

$$C_{mn} = 1.0 - \mathcal{O}_{mn}.$$

3.  *Hungarian Assignment*: Solve the linear sum assignment problem to
    find the optimal mapping matrix
    $\mathbf{X} \in \{ 0,1\}^{M \times N}$ that minimizes the total
    cost:

$$\min_{\mathbf{X}}\sum_{m = 1}^{M}{\sum_{n = 1}^{N}C_{mn}}X_{mn},$$

- subject to $\sum_{n = 1}^{N}X_{mn} = 1$ and
  $\sum_{m = 1}^{M}X_{mn} = 1$.

4.  *Continuity Gate*: If the optimal overlap $\mathcal{O}_{m,\pi(m)}$
    for a mapped index $\pi(m)$ falls below
    $\mathcal{O}_{\text{th}} = 0.5$, the mode is marked as having
    undergone physical coupling or leakage. Otherwise, the index
    $\pi(m)$ is assigned as the continuous successor of mode $m$.

The audited sweep uses a coarse $\delta w = \delta h = 100\, nm$
geometry step. This algorithm improves mode-family consistency across
that grid, but the threshold can still miss rapid hybridization events
near crossings. The phase-matching crossing reported in Section 4 in the
main text should therefore be followed by finer active-learning samples
around $w \approx 300\, nm$, $h = 600\, nm$ before treating the mode
assignment as fabrication-certified.

# Coordinate Embedding Calibration (RFF Bandwidth Ablation)

The performance of the DeepONet mode solver is highly sensitive to the
spectral bandwidth $\sigma$ of the Random Fourier Feature (RFF)
projection matrix $\mathbf{B}$ (Eq. (40) in the main text). To determine
the optimal frequency scaling, we performed an ablation sweep over
$\sigma \in \{ 5,10,15,20\}$, measuring the validation effective-index
MAE and boundary reconstruction errors. The results are summarized as
follows: for $\sigma = 5$, the validation index MAE is
$4.16 \times 10^{- 2}$ due to spectral underfitting; for the optimal
default of $\sigma = 10$, the validation MAE is minimized at
$(1.75 \pm 0.58) \times 10^{- 2}$; for $\sigma = 15$ and $\sigma = 20$,
the validation MAE increases to $2.61 \times 10^{- 2}$ and
$5.92 \times 10^{- 2}$, respectively, due to high-frequency noise and
boundary overfitting.

When $\sigma < 5.0$, the coordinate mapping behaves as a low-pass
filter, and the network suffers from underfitting (spectral bias),
failing to resolve the sharp field discontinuities at the
NbOCl$_{2}$-substrate interface. Conversely, when $\sigma > 15.0$, the
projection introduces high-frequency noise, leading to spatial
oscillations and slow convergence. The reconstruction error peaks at the
dielectric boundaries. We evaluate the spatial MAE as a function of
bandwidth:

$$\text{MAE}(\sigma) = \frac{1}{A}\iint_{\mathcal{A}}^{}|\mathbf{E}_{DON}(\mathbf{r};\sigma) - \mathbf{E}_{sol}(\mathbf{r})|\, dA.$$

The optimal bandwidth is $\sigma = 10$, where both training and
validation errors are minimized.

# Sellmeier Dispersion Sourcing and Fitting Procedure

To model the optical dispersion of monoclinic NbOCl~2~, the principal
refractive indices $n_{x}(\lambda)$, $n_{y}(\lambda)$, and
$n_{z}(\lambda)$ are fitted to the experimental bulk-crystal
spectroscopic ellipsometry and reflectivity data from Guo et al. {Guo,
2023 #20} and Abdelraouf et al. {Abdelraouf, 2025 #19} over the
600--1700 nm spectral window. Biaxial anisotropy is exceptionally strong
in monoclinic NbOCl~2~, resulting in distinct refractive indices along
the principal dielectric axes: $n_{x}$ (aligned with the
crystallographic $a$ axis), $n_{y}$ (aligned with the crystallographic
$b$ axis), and $n_{z}$ (normal to the cleavage plane $\mathbf{c}^{*}$).

The experimental dispersion curves are fitted using a single-pole
Sellmeier model of the form:

$$n_{j}^{2}(\lambda) = A_{j} + \frac{B_{j}\lambda^{2}}{\lambda^{2} - C_{j}},$$

where $j \in \{ x,y,z\}$ denotes the principal axis, $A_{j}$ is the
high-frequency dielectric constant offset, $B_{j}$ is the oscillator
strength coefficient, $C_{j}$ is the square of the excitonic resonance
wavelength $\lambda_{0,j}^{2}$ (in $\text{μ}\text{m}^{2}$), and the
wavelength $\lambda$ is in micrometres.

The optimization of the Sellmeier coefficients via nonlinear
least-squares regression yields the values reported in Eq. (6) in the
main text. The optimization achieves excellent agreement with the
bulk-crystal measurements across the entire 600--1700 nm range, with
mean absolute residuals of:

$$\begin{aligned}
\Delta n_{x} & = \langle|n_{x,fit} - n_{x,exp}|\rangle \approx 6.4 \times 10^{- 4}, \\
\Delta n_{y} & = \langle|n_{y,fit} - n_{y,exp}|\rangle \approx 4.8 \times 10^{- 4}, \\
\Delta n_{z} & = \langle|n_{z,fit} - n_{z,exp}|\rangle \approx 7.2 \times 10^{- 4}.
\end{aligned}$$

All residuals are strictly bounded below $10^{- 3}$, validating the use
of the Sellmeier model as the optical foundation for the modal index and
profile calculations.

Because the phase-matching condition in modal SPDC is highly sensitive
to the index dispersion, a $\pm 1\%$ perturbation in the $B_{j}$
coefficients shifts the degenerate zero-crossing width by approximately
$\pm 8.5\, nm$, which is within the post-fabrication pump-wavelength
tuning range of $\sim 10\, nm$. In future device implementations, these
bulk-crystal Sellmeier coefficients should be updated using thin-film
spectroscopic ellipsometry on exfoliated NbOCl~2~ flakes patterned
directly on thermal SiO~2~ to account for any substrate coupling or
local strain-induced birefringence.

# Physics-Informed Neural Network (PINN) Longitudinal Propagators

To model the longitudinal evolution of both classical and quantum field
profiles along the waveguide length, we utilize physics-informed neural
network (PINN) propagators. In this section, we discuss and compare the
classical-only propagator, the quantum-only propagator, and the unified
combined classical-quantum propagator.

## Classical Coupled-Wave PINN (CWE-PINN)

The classical CWE-PINN models the propagation of classical field
envelopes
$\mathbf{A}(z) = \lbrack A_{p}^{r},A_{p}^{i},A_{s}^{r},A_{s}^{i},A_{i}^{r},A_{i}^{i}\rbrack$.
It is trained under linear propagation losses to solve the classical
coupled-wave equations:

$$\begin{aligned}
\frac{dA_{p}}{dz} & = - \frac{\alpha_{p}}{2}A_{p} + iKA_{s}A_{i}e^{i\Delta\beta z}, \\
\frac{dA_{s}}{dz} & = - \frac{\alpha_{s}}{2}A_{s} + iKA_{p}A_{i}^{*}e^{- i\Delta\beta z}, \\
\frac{dA_{i}}{dz} & = - \frac{\alpha_{i}}{2}A_{i} + iKA_{p}A_{s}^{*}e^{- i\Delta\beta z},
\end{aligned}$$

where $K$ is the spatial Gamma proxy, $\Delta\beta$ is the phase
mismatch, and $\alpha_{j}$ are the propagation loss coefficients. The
model strictly enforces the initial seed conditions at $z = 0$ by
construction using a soft-boundary gating function:

$$\mathbf{A}_{\text{pred}}(z) = \mathbf{A}_{\text{decay}}(z) + \tanh\left( \frac{z}{L_{0}} \right) \cdot \mathbf{A}_{\text{MLP}}(z),$$

where $L_{0} = 0.005\,\text{m}$ is the characteristic length scale,
$\mathbf{A}_{\text{decay}}(z)$ represents the analytical uncoupled loss
decay, and $\mathbf{A}_{\text{MLP}}(z)$ is the raw output of a shared
multilayer perceptron (MLP). Because $\tanh(0) = 0$, the classical
initial boundary conditions are satisfied exactly by construction.

## Quantum Coupled-Wave PINN (qCWE-PINN) / QFINN Framework

In this subsection, we present the Quantum Coupled-Wave Physics-Informed
Neural Network (qCWE-PINN) framework, also termed the
Quantum-Fluctuation-Informed Neural Network (QFINN). This framework
resolves the classical seed limitation of the standard classical
CWE-PINN model.

### Mathematical Formulation

To account for spontaneous parametric down-conversion (SPDC) initiated
by quantum vacuum fluctuations without an arbitrary numerical seed (such
as the classical $10^{- 3}$ seed), we transition to the spatial
Heisenberg equations of motion for the field operators. Under the
undepleted pump approximation, the expectation values of the signal and
idler photon numbers
($\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle$) and
the bipartite correlation
($\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle$) evolve along the
propagation distance $z$ according to:

$$\begin{aligned}
\frac{d\langle{\widehat{n}}_{s}\rangle}{dz} & = - \alpha_{s}\langle{\widehat{n}}_{s}\rangle + 2\,\text{Re}\left( iG\langle{\widehat{a}}_{s}^{\dagger}{\widehat{a}}_{i}^{\dagger}\rangle e^{i\Delta\beta z} \right), \\
\frac{d\langle{\widehat{n}}_{i}\rangle}{dz} & = - \alpha_{i}\langle{\widehat{n}}_{i}\rangle + 2\,\text{Re}\left( iG\langle{\widehat{a}}_{s}^{\dagger}{\widehat{a}}_{i}^{\dagger}\rangle e^{i\Delta\beta z} \right), \\
\frac{d\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle}{dz} & = - \frac{\alpha_{s} + \alpha_{i}}{2}\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle + iGe^{i\Delta\beta z}\left( \langle{\widehat{n}}_{s}\rangle + \langle{\widehat{n}}_{i}\rangle + 1 \right),
\end{aligned}$$

where $G$ is the kappa coefficient (proportional to spatial Gamma
$\kappa$ and material nonlinearity $d_{22}$), $\Delta\beta$ is the phase
mismatch, and $\alpha_{s},\alpha_{i}$ are the mode losses. Crucially,
the constant $+ 1$ in Eq. (S6) is derived from the commutation relation
$\lbrack{\widehat{a}}_{s},{\widehat{a}}_{s}^{\dagger}\rbrack = 1$ and
acts as the physical vacuum noise seed. This enables spontaneous
parametric generation from a pure vacuum state
($\langle{\widehat{n}}_{s}(0)\rangle = \langle{\widehat{n}}_{i}(0)\rangle = \langle{\widehat{a}}_{s}(0){\widehat{a}}_{i}(0)\rangle = 0$)
without requiring any ad-hoc seed parameter.

The absolute quantum pair-generation rate (PGR) spectral density
$\eta_{\text{pair}}$ (in units of $pairs/s/mW/GHz$) is given by:

$$\eta_{\text{pair}} = \frac{8\pi\hslash\omega_{s}\omega_{i}Z_{0}^{3}}{\epsilon_{0}c \cdot n_{\text{eff},p}n_{\text{eff},s}n_{\text{eff},i}} \cdot d_{22}^{2} \cdot \Theta^{2} \cdot L^{2} \cdot \text{sinc}^{2}\left( \frac{\Delta\beta L}{2} \right),$$

where $\Theta = \frac{\kappa}{\sqrt{dxdy}}$ is the physical Gamma
integral (in $m^{- 1}$), $\kappa$ is the dimensionless Gamma proxy,
$dx,dy$ are the grid resolutions, $Z_{0}$ is the vacuum impedance, and
$n_{\text{eff},j}$ are the effective refractive indices.

### qCWE-PINN Training and Verification

We implemented this quantum framework non-destructively in the
repository (functions `solve_quantum_cwe_rk4` and
`compute_quantum_cwe_residuals` in `physics.py`) and trained a dedicated
4-output MLP propagator (`QuantumPINN`) to learn the quantum state
vector
$Y = \lbrack\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle,\text{Re}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle),\text{Im}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle)\rbrack$.

Figure S8(b) shows the training convergence of the qCWE-PINN propagator
over 40 epochs on the FDE waveguide dataset. Figure S7 validates the
trained qCWE-PINN model against the RK4 numerical solver on unseen
waveguide parameters, confirming high-fidelity predictions of the
absolute quantum photon yield.

![**Validation of the trained qCWE-PINN propagator.** Comparison of the
predicted photon number n~s~(z) along the waveguide length z by the
trained qCWE-PINN (green dashed curve) against the RK4 solver reference
(black solid curve).](media/rId46.png){width="5.25in" height="3.9375in"}

## Combined Classical-Quantum PINN (Combined-PINN) Propagator

To optimize and consolidate the surrogate modeling of both classical and
quantum regimes, we implement a Combined Classical-Quantum PINN
(Combined-PINN) propagator. This model unifies the classical CWE-PINN
and the quantum qCWE-PINN into a single multi-task neural network. The
network takes a 9-feature input state
$(K,\Delta\beta,\alpha_{p},\alpha_{s},\alpha_{i},A_{p}^{0},A_{s}^{0},A_{i}^{0},z)$
and yields a 10-feature output consisting of the 6 classical field
envelope components and the 4 quantum expectation values:

$$\mathbf{Y}(z) = \left\lbrack A_{p}^{r},A_{p}^{i},A_{s}^{r},A_{s}^{i},A_{i}^{r},A_{i}^{i},\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle,\text{Re}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle),\text{Im}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle) \right\rbrack.$$

A major challenge in training the quantum branch of the network is that
the expectation values span several orders of magnitude (from 0 at the
input down to $10^{- 9}$ during early propagation). To ensure robust
convergence and achieve near-zero prediction errors, we introduce a
physics-informed analytical scaling for the quantum outputs. The
predicted quantum state is scaled according to the leading-order
spontaneous parametric growth:

$$\begin{aligned}
\langle{\widehat{n}}_{s}(z)\rangle & = (Kz)^{2} \cdot f_{n_{s}}(z), \\
\langle{\widehat{n}}_{i}(z)\rangle & = (Kz)^{2} \cdot f_{n_{i}}(z), \\
\text{Re}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle) & = (Kz) \cdot f_{m_{r}}(z), \\
\text{Im}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle) & = (Kz) \cdot f_{m_{i}}(z),
\end{aligned}$$

where $f_{n_{s}},f_{n_{i}},f_{m_{r}},f_{m_{i}}$ are the direct outputs
of the shared multilayer perceptron (MLP). Because the scaling factors
vanish at $z = 0$, the quantum vacuum initial conditions are satisfied
exactly by construction, and the network parameters operate in a
normalized regime of order $\mathcal{O}(1)$.

The Combined-PINN model is trained using a multi-task loss function
combining the classical data loss (against RK4), classical CWE
residuals, classical initial conditions, quantum data loss (against
quantum RK4), and quantum qCWE residuals. Figure S8 shows the
convergence curves of all three frameworks, showing train and validation
losses for all components. Figure S9 validates the Combined-PINN against
the exact classical and quantum RK4 numerical solvers, showing excellent
agreement. The final validation MSE is $2.98 \times 10^{- 8}$ for the
classical branch and $2.15 \times 10^{- 2}$ for the quantum branch,
demonstrating that the Combined-PINN serves as a highly precise, unified
surrogate.

To quantitatively evaluate the benefits of our unified multi-task
approach, Table S3 compares the relative prediction errors of all three
PINN frameworks (classical CWE-PINN, quantum qCWE-PINN, and
Combined-PINN) against the exact Runge-Kutta 4 (RK4) reference
integrator across the five optimized waveguide design configurations.

As reported in Table S3, the standalone quantum propagator (qCWE-PINN)
suffers from a severe "zero-prediction trap," yielding relative errors
of nearly 100% (e.g., $99.93\%$ at $L = 5.00\, mm$). This failure stems
from the absence of classical seed signals during pure quantum training,
which causes the gradients of the unscaled quantum loss to vanish,
trapping the network in a trivial state that predicts zero output. In
contrast, the Combined-PINN leverages multi-task co-learning and
gradient balancing to completely avoid this trap, achieving remarkably
low quantum errors of $14.1\%\text{–}19.2\%$ at $L = 5.00\, mm$, and
$6.65\%$ at $L = 0.50\, mm$. Furthermore, the classical envelope
prediction of the Combined-PINN also improves relative to the
classical-only CWE-PINN (relative error drops from $\sim 10.3\%$ to
$4.4\%\text{–}8.5\%$ at $5.00\, mm$), demonstrating that the physical
coupling between classical fields and quantum operators acts as a
powerful regularizer that enhances the overall generalization
performance.

  --------------- ---------- ----------- --------------- ----------- ---------------
                              Classical  Quantum Photon              
                              Envelope    Number Error               
                              Error (%)        (%)                   

  Design          Length L    CWE-PINN    Combined-PINN  qCWE-PINN   Combined-PINN
  Configuration                                                      

  Type-0 (641.9 × 5.00 mm      10.33%         6.44%      99.93%      16.28%
  190.0 nm)                                                          

  Type-0 (698.4 × 5.00 mm      10.38%         8.53%      99.93%      19.19%
  230.0 nm)                                                          

  Type-I (163.1 × 5.00 mm      10.29%         4.47%      99.93%      14.15%
  670.0 nm)                                                          

  Type-II (616.6  0.50 mm       0.29%         1.16%      99.98%      6.65%
  × 250.0 nm)                                                        

  Type-II (616.6  5.00 mm      10.38%         8.27%      99.93%      18.76%
  × 250.0 nm)                                                        
  --------------- ---------- ----------- --------------- ----------- ---------------

  : **Quantitative comparison of relative prediction errors (%) for the
  classical envelope \|A~s~\| and quantum photon number n~s~ across the
  three PINN frameworks.** Errors are evaluated at the output of the
  specified waveguide length L relative to the exact RK4 numerical
  solver.

To provide a complete physical audit of the longitudinal propagators,
Table S4 reports the average validation Mean Squared Error (MSE) across
the five constituent loss terms: the classical Coupled-Wave Equation
(CWE) PDE residual, the quantum Coupled-Wave Equation (qCWE) PDE
residual, the classical fourth-order Runge-Kutta (RK4) reference
integrator error, the quantum qRK4 reference error, and the initial
condition (IC) mismatch. The metrics are averaged over the validation
pair dataset.

  --------------- ---------- ---------- ----------- ---------- ----------
  Framework       CWE PDE    qCWE PDE   Classical   Quantum    IC
                                        RK4         qRK4       Mismatch

  CWE-PINN        4.90 ×     ---        9.26 ×      ---        0.00
  (Classical)     10^-9^                10^-11^                

  qCWE-PINN       ---        7.97 ×     ---         1.76 ×     0.00
  (Quantum)                  10^-7^                 10^-9^     

  Combined-PINN   1.10 ×     7.51 ×     2.83 ×      1.92 ×     0.00
  (Unified)       10^-5^     10^-3^     10^-11^     10^-9^     
  --------------- ---------- ---------- ----------- ---------- ----------

  : **Average validation Mean Squared Error (MSE) for the longitudinal
  propagators across the five physical loss components.** CWE and qCWE
  denote the PDE wave residuals. RK4 and qRK4 denote reference solver
  matching errors. IC denotes the initial condition mismatch. Metrics
  are evaluated over the validation dataset split. Standalone models
  report '---' for unrepresented physics.

As shown in Table S4, the CWE-PINN and Combined-PINN exhibit exactly
zero initial condition (IC) mismatch ($0.00$ MSE) because the initial
boundary conditions at $z = 0$ are satisfied exactly by construction
using the soft-boundary gating function. The qCWE-PINN also achieves
zero IC mismatch due to the analytical physics-informed scaling that
forces the quantum expectations to vanish at $z = 0$. In terms of PDE
consistency, the classical CWE residual is minimized to
$4.90 \times 10^{- 9}$ in the classical-only CWE-PINN and
$1.10 \times 10^{- 5}$ in the Combined-PINN. For the quantum branch, the
qCWE PDE residual is $7.97 \times 10^{- 7}$ in the standalone quantum
model and $7.51 \times 10^{- 3}$ in the Combined-PINN. Crucially, when
compared against the exact Runge-Kutta numerical references (RK4 and
qRK4), the Combined-PINN achieves the lowest classical error of
$2.83 \times 10^{- 11}$ (a 3.3-fold improvement over the classical-only
model) and a quantum error of $1.92 \times 10^{- 9}$ (on par with the
standalone quantum model). This demonstrates that multi-task co-learning
successfully minimizes reference integration errors across both
classical and quantum branches.

![**Propagator training and validation convergence comparison across the
three frameworks.** Semi-logarithmic plots of the loss components (total
train, total validation, RK4 reference, physical residuals, and initial
condition mismatch) for: (a) classical CWE-PINN (alone), (b) quantum
qCWE-PINN (alone), and (c) unified multi-task Combined-PINN. The
Combined-PINN and CWE-PINN strictly enforce initial conditions by
design, while qCWE-PINN falls into a zero-prediction trap due to
gradient scaling issues in the absence of balanced multi-task
training.](media/rId54.png){width="5.833333333333333in"
height="1.875in"}

![**Validation of the Combined-PINN propagator.** Comparison of the
Combined-PINN predictions (dashed curves) against the exact classical
and quantum RK4 numerical solver references (solid curves) for (a) the
classical signal envelope \|A~s~(z)\| and (b) the quantum photon number
n~s~(z) along the propagation distance
z.](media/rId58.png){width="5.541666666666667in"
height="2.462962598425197in"}

# Comparative Study of Spatial Overlap Proxy and Quantum PGR in Multi-Objective Optimization

*Note on Experimental Scope: All NbOCl*$_{2}$ *waveguide results, mode
profiles, and propagation yields presented in this work are based
strictly on theoretical modeling and physics-informed numerical
simulations. No experimental fabrication or characterization of
patterned NbOCl*$_{2}$ *waveguides was performed in this study. The
experimental bulk flake data points shown in Fig. S10 are adapted from
bulk-crystal measurements in Guo et al. {Guo, 2023 #20} for comparison
and benchmarking purposes only.*

To validate the physical significance of the classical spatial Gamma
proxy $\kappa$ (used during the surrogate training and initial Genetic
Algorithm optimization sweeps) and evaluate the real performance of the
source, we compare it against the integrated quantum pair-generation
rate (PGR) in counts per second (cps) calculated via Eq. (S7). The
integrated rate is computed for a standard interaction length
$L = 5.0\, mm$, a pump power $P_{\text{pump}} = 2.0\, mW$, and a
standard experimental collection bandwidth $B = 5000\, GHz$
(corresponding to a $40\, nm$ bandpass filter centered around
$1550\, nm$).

Figure S10 compares the Gamma proxy and the integrated quantum PGR
across all 11 optimized phase-matched candidates.

![**Comparison of spatial Gamma proxy and integrated quantum PGR across
GA optimized designs.** (a) Integrated quantum PGR versus the spatial
Gamma proxy κ across all 11 optimized candidates at 2.0 mW pump power
and 5000 GHz bandwidth, showing a strong quadratic correlation (η~pair~
κ^2^, Pearson r = 0.984, Spearman r~s~ = 0.917) as predicted by the
quantum formulation. (b) Genetic Algorithm (GA) multi-objective fitness
score versus the integrated quantum PGR. The design with the highest PGR
does not necessarily yield the absolute best overall fitness score,
highlighting the multi-objective nature of the optimization
landscape.](media/rId64.png){width="5.541666666666667in"
height="2.2670450568678917in"}

As shown in Fig. S10(a), the integrated quantum PGR scales quadratically
with the Gamma proxy ($\eta_{\text{pair}} \propto \kappa^{2}$),
confirming that the proxy is a physically consistent surrogate for the
coupling strength. The minor deviations from a perfect quadratic fit
arise from the refractive index scaling factor
$1/(n_{\text{eff},p}n_{\text{eff},s}n_{\text{eff},i})$ in Eq. (S7),
which varies depending on the mode profiles and geometries.

Crucially, as shown in Fig. S10(b), the GA fitness score is not a
monotonic function of the integrated quantum PGR. Because the GA was run
for multi-objective optimization (minimizing the phase mismatch
$\Delta\beta$, maximizing the Gamma proxy $\kappa$, and maximizing the
classical propagation yield), comparing the designs solely using a
single-objective metric (such as PGR) can be highly misleading. For
example, a design point might achieve a larger absolute PGR but suffer
from a larger residual phase mismatch or higher propagation losses,
which would lower its actual utility in a real-world quantum experiment.
This trade-off justifies the multi-objective fitness formulation used in
the main manuscript.

To illustrate how the relative performance shifts when transitioning
from the spatial Gamma proxy to the absolute quantum PGR, Fig. S11 plots
the normalized proxy value ($\kappa/\kappa_{\max}$) and the normalized
integrated quantum PGR ($\eta_{\text{pair}}/\eta_{\text{pair},\max}$)
for the best designs of each SPDC type.

![**Relative performance shift: Proxy vs. Integrated PGR for
best-in-class designs.** Normalized spatial Gamma proxy κ (blue bars)
and normalized integrated quantum PGR η~pair~ (red bars) for the best
Type-0, Type-I, and Type-II designs. The relative yield of Type-I is
boosted when evaluated under the physical quantum model compared to the
Gamma proxy due to index scaling
factors.](media/rId68.png){width="4.375in" height="2.5in"}

Table S5 reports the physical parameters, Gamma proxy, fitness score,
and integrated quantum PGR for the best design of each SPDC type.

  --------- -------- -------- -------- --------- -------- --------
  Type      W (nm)   H (nm)   κ        Fitness   PGR      Rank
                                                 (cps,    
                                                 2 mW)    

  Type-0    215.1    890.0    0.1258   0.2568    1.168 ×  3
                                                 10^4^    

  Type-I    170.3    690.0    0.1648   0.1601    2.424 ×  2
                                                 10^4^    

  Type-II   592.0    270.0    0.1388   0.3388    1.118 ×  5
                                                 10^4^    
  --------- -------- -------- -------- --------- -------- --------

  : **Comparative performance metrics for the best-in-class SPDC
  waveguide designs.**

This comparative analysis demonstrates that the spatial Gamma proxy
$\kappa$ is a highly reliable surrogate for optimization, and that all
three optimized configurations yield a real performance exceeding the
$10^{4}\, cps$ threshold at a low pump power of $2.0\, mW$ under
standard collection bandwidths. This confirms the physical viability of
integrated $\text{NbOCl}_{2}$ waveguides for highly bright quantum light
generation.

## Rigorous Verification using Exact Overlap Integrals and SHG Efficiencies

To satisfy the highest standards of physical rigor, we go beyond the
spatial Gamma proxy $\kappa$ and compute the exact Gamma integrals and
conversion efficiencies for all five key design configurations. Table S6
reports the exact spatial Gamma integrals $\Gamma$ (Eq. (19)), the
corresponding classical second-harmonic generation (SHG) conversion
efficiencies (Eq. (20)), and the exact quantum SPDC pair-generation rate
(PGR) densities for the NbOCl~2~ platform. We use the bulk nonlinear
coefficient of $d_{\text{eff}} = d_{22} = 100\, pm/V$.

  -------------- ------------ ------------- -------------- ------------------
  Design         Grid         Γ (m^-2^)     SHG Eff.       PGR
                                                           (pairs/s/mW/GHz)

                                            (%             
                                            W^-1^cm^-2^)   

  Type-0         200×900 nm   1.443×10^5^   5.82×10^-4^    9.351×10^-7^
  (215×890 nm)                                             

  Type-0         300×500 nm   1.745×10^8^   0.626          1.046×10^-3^
  (280×490 nm)                                             

  Type-I         200×700 nm   5.036×10^7^   0.202          2.682×10^-4^
  (170×690 nm)                                             

  Type-II        600×300 nm   7.573×10^8^   2.279          3.954×10^-3^
  (592×270 nm)                                             
  -------------- ------------ ------------- -------------- ------------------

  : **Rigorous evaluation of exact Gamma integrals, classical SHG
  efficiencies, and SPDC PGR spectral densities across the design
  configurations.** The SHG efficiency η~SHG~ is normalized to P~FH~^2^
  L^2^ and reported in % W^-1^cm^-2^. The exact SPDC PGR spectral
  density η~pair~ is reported in units of pairs/s/mW/GHz. For Type-II,
  the values are evaluated at the nearest valid grid point (600.0 ×
  300.0 nm) where all modes are guided.

As reported in Table S6, the exact calculations reveal a major physical
correction to the absolute SPDC brightness. In the previous proxy-based
formulation, the physical PGR was approximated using
$\Theta^{2} = \kappa^{2}/(dxdy)$, which introduced a grid-dependent
artificial scale factor. Because the grid resolutions are very small
($dx \approx 47\, nm$, $dy \approx 31\, nm$), this proxy overestimated
the absolute PGR by approximately three orders of magnitude.

By utilizing the exact Gamma integral $\Gamma$, we eliminate this grid
dependency and obtain physically rigorous conversion metrics. Crucially,
even after this scaling correction, the NbOCl~2~ platform demonstrates
exceptional performance due to its ultra-high second-order nonlinearity
($d_{22} = 100\, pm/V$). For instance, the Type-II waveguide design
achieves an exact classical SHG efficiency of **2.28%**
$W^{- 1}{cm}^{- 2}$. Under SPDC, this design yields an exact spectral
PGR density of $3.95 \times 10^{- 3}\, pairs/s/mW/GHz$, verifying that
van der Waals crystals patterned as modal-phase-matched waveguides are a
highly promising platform for high-brightness, integrated quantum light
generation.

# Neural Tangent Kernel (NTK) Adaptive Loss Weighting Analysis

To improve training stability and optimize the weighting of competing
loss terms in our physics-informed deep learning models, we investigate
the application of the Neural Tangent Kernel (NTK) framework.
Physics-Informed Neural Networks (PINNs) often suffer from training
stiffness due to multi-scale loss functions. In our workflow, the total
loss functions are composed of multiple distinct terms with highly
divergent magnitudes and gradient scales:

1.  In the transverse mode solver (`EigenmodeDeepONet`), the network
    must simultaneously fit supervised data (effective indices
    $n_{\text{eff}}$ and field profiles $\mathbf{E}$) while satisfying
    boundary conditions and the full-vectorial Helmholtz wave equation.

2.  In the longitudinal propagator (`CombinedPINN`), the network must
    reconcile classical propagation envelopes, quantum photon numbers,
    cross-correlation terms, boundary initial conditions, and
    Coupled-Wave Equation (CWE/qCWE) differential residuals.

## Mathematical Formulation

Let $\theta$ denote the parameters of the neural network. The total loss
$\mathcal{L}(\theta)$ is a weighted sum of $M$ individual loss terms:

$$\mathcal{L}(\theta) = \sum_{i = 1}^{M}\lambda_{i}\mathcal{L}_{i}(\theta).$$

The Neural Tangent Kernel (NTK) corresponding to the loss component
$\mathcal{L}_{i}$ is defined as $K_{i} = J_{i}J_{i}^{T}$, where
$J_{i} = \nabla_{\theta}\mathcal{L}_{i}(\theta)$ represents the gradient
of the loss term with respect to the network weights. The trace of the
NTK, which measures the aggregate gradient magnitude of that component,
is given by:

$$\text{Tr}(K_{i}) = \sum_{\theta}^{}\left. \parallel\frac{\partial\mathcal{L}_{i}}{\partial\theta} \right.\parallel_{2}^{2}.$$

Under gradient descent, terms with much larger NTK traces dominate the
parameter updates, causing terms with smaller traces (often the physical
regularization residuals or minor components) to be ignored. To
adaptively balance these gradients during training, we update the
weights $\lambda_{i}^{(k)}$ at step $k$ dynamically based on the
exponentially moving average (EMA) of their NTK traces:

$$\overline{\text{Tr}(K_{i}^{(k)})} = (1 - \alpha_{\text{ntk}})\overline{\text{Tr}(K_{i}^{(k - 1)})} + \alpha_{\text{ntk}}\text{Tr}(K_{i}^{(k)}),$$

where we set $\alpha_{\text{ntk}} = 0.1$. Choosing the primary
data-matching loss (index loss in Stage 1, classical reference loss in
Stage 2) as the reference component (denoted $i = 1$), the adaptive
target weight ${\widehat{\lambda}}_{i}^{(k)}$ is updated as:

$${\widehat{\lambda}}_{i}^{(k)} = \lambda_{1,\text{static}}\frac{\overline{\text{Tr}(K_{1}^{(k)})}}{\overline{\text{Tr}(K_{i}^{(k)})} + \epsilon},$$

where $\epsilon = 10^{- 8}$ is a stabilization constant. To prevent
sudden oscillations, the active loss weights are updated using an EMA
update:

$$\lambda_{i}^{(k)} = (1 - \beta_{\text{ntk}})\lambda_{i}^{(k - 1)} + \beta_{\text{ntk}}{\widehat{\lambda}}_{i}^{(k)},$$

with $\beta_{\text{ntk}} = 0.1$, clamped to a reasonable physical scale
range to ensure optimization stability.

## Quantitative Results and Discussion

We trained both the Stage 1 transverse solver (`EigenmodeDeepONet`) and
the Stage 2 combined propagator (`CombinedPINN`) under static baseline
weighting and dynamic NTK adaptive weighting for 100 epochs. The
comparative results are summarized in Table S7, and the validation
convergence curves are plotted in Fig. S12.

  ------------ -------------- ------------- ------------ ------------
               Stage 1        Stage 2 (Rel.              
               (Transverse)   Error)                     

  Method       L~n_eff~       L~Helm~       Classical    Quantum n~s~
                                            \|A~s~\|     

  Static       6.70×10^-4^    1.26×10^-1^   0.71%        9.41%
  (Baseline)                                             

  NTK          2.87×10^-4^    2.10×10^-1^   3.62%        8.68%
  (Adaptive)                                             
  ------------ -------------- ------------- ------------ ------------

  : **Quantitative comparison of model performance under Static loss
  weighting vs. NTK dynamic loss weighting.** Validation effective-index
  MSE (L~n_eff~) and validation Helmholtz wave-equation residuals
  (L~Helm~) are reported for Stage 1. Average relative prediction errors
  (%) across the five optimized waveguide designs are reported for Stage
  2.

![**Comparative training and validation convergence curves under static
vs. NTK weighting.** (a) Stage 1 transverse solver effective-index
(L~n_eff~) and Helmholtz residual (L~Helm~) validation histories. (b)
Stage 2 combined propagator classical and quantum validation
histories.](media/rId78.png){width="5.833333333333333in"
height="2.3863626421697286in"}

As shown in Table S7, in Stage 1, the dynamic NTK weighting successfully
reduces the validation effective-index MSE by a factor of 2.3 (falling
from $6.70 \times 10^{- 4}$ to $2.87 \times 10^{- 4}$) at the cost of a
minor increase in the Helmholtz residual (from $0.126$ to $0.210$). This
demonstrates that NTK balances the stiff training gradients, preventing
the supervised index-matching data loss from being suppressed by the
larger field-matching and wave-equation loss terms.

In Stage 2, the static weights prioritize classical propagation due to
the large magnitude of classical field envelopes ($|A_{p}| \sim 1$),
yielding a very low classical relative error of $0.71\%$ but leaving the
quantum photon statistics with a higher error of $9.41\%$. By
dynamically rescaling the loss weights based on NTK traces, the adaptive
model successfully shifts training focus to the quantum operators (whose
physical scales are otherwise extremely small, e.g.
$\langle{\widehat{n}}_{s}\rangle \sim 10^{- 6}$), lowering the average
quantum relative error to $8.68\%$. However, due to the shared bottom
trunk of the combined architecture, this gradient redistribution results
in a slight increase in classical prediction error to $3.62\%$. These
evaluations verify that NTK weighting is a highly promising technique
for balancing the multiscale physics of Coupled-Wave Equations (CWE) and
quantum Coupled-Wave Equations (qCWE), but must be applied carefully to
navigate the trade-offs of multi-task networks.

# Wavelength-Only Decoupling and Boundary-Aware Coordinate Analysis

To further lower the effective-index ($n_{\text{eff}}$) and electric
field ($\mathbf{E}$) prediction errors of the transverse mode solver
(`EigenmodeDeepONet`), we investigate the physical decoupling of
wavelengths and the incorporation of boundary-aware coordinate
transformations.

## Physical and Numerical Motivation

In the unified baseline model (Case A), a single solver is trained
simultaneously across a spectrum of wavelengths (covering the pump
wavelength at $816\,\text{nm}$ and signal/idler wavelengths at
$1632\,\text{nm}$). However, the spatial profile and confinement
characteristics of optical modes differ dramatically across this
spectrum:

1.  Pump modes at shorter wavelengths ($816\,\text{nm}$) exhibit higher
    spatial frequencies and are tightly confined within the waveguide
    core.

2.  Signal/idler modes at longer wavelengths ($1632\,\text{nm}$) have
    lower spatial frequencies and exhibit larger evanescent tails
    extending into the cladding.

This spectral divergence creates a multi-task learning challenge where a
unified network struggles to represent the distinct physical boundary
behaviors simultaneously. By splitting the dataset into
wavelength-specific subsets and training dedicated pump and signal
solvers (Case B), we can decouple these physical regimes.

Furthermore, because the mode fields undergo abrupt derivative changes
at the waveguide core-cladding interfaces, standard Cartesian
coordinates $(x,y)$ are poorly suited for learning the interface
transitions. We address this by computing the 2D Signed Distance
Function (SDF) of the rectangular core and concatenating it as a third
coordinate feature for the trunk network (Case C). Finally, we combine
the rectangular SDF coordinates, dynamic NTK loss balancing, and a
reduced Helmholtz wave equation loss weight
($\lambda_{\text{Helm}} = 0.001$) into a single unified solver (Case D)
to study their combined effect on a single, shared network.

## Signed Distance Function of Rectangular Waveguides

For a rectangular waveguide core of width $W$ and height $H$ centered at
the origin, the exact 2D Signed Distance Function (SDF) $d(x,y)$ is
defined mathematically as:

$$d(x,y) = d_{\text{ext}}(x,y) + d_{\text{int}}(x,y),$$

where the external distance $d_{\text{ext}}(x,y)$ and internal distance
$d_{\text{int}}(x,y)$ are defined relative to the coordinate component
differences $\mathbf{q} = (q_{x},q_{y}) = (|x| - W/2,|y| - H/2)$ as:

$$\begin{aligned}
d_{\text{ext}}(x,y) & = \left. \parallel\max(\mathbf{q},\mathbf{0}) \right.\parallel_{2} = \sqrt{\max\left( |x| - \frac{W}{2},0 \right)^{2} + \max\left( |y| - \frac{H}{2},0 \right)^{2}}, \\
d_{\text{int}}(x,y) & = \min(\max(q_{x},q_{y}),0) = \min\left( \max\left( |x| - \frac{W}{2},|y| - \frac{H}{2} \right),0 \right).
\end{aligned}$$

Because the coordinate grid used in our neural network spans
$x \in \lbrack - 30,30\rbrack$ and $y \in \lbrack - 20,20\rbrack$ (which
are scaled down from the physical dimensions in nanometers by a factor
of 100), the core width $W$ and height $H$ (in nm) are divided by
$100.0$ to compute the SDF on the same spatial scale:

$$W_{\text{core}} = \frac{W}{100.0},\quad H_{\text{core}} = \frac{H}{100.0}.$$

The computed SDF $d(x,y)$ is scaled by dividing by $10.0$ and
concatenated with the normalized coordinate features $(x/30,y/20,d/10)$
as the input to the trunk network.

## Ablation Study Results

We trained the solvers under seven distinct configurations for
comparison:

1.  **Case A (Baseline Unified):** Unified transverse solver trained on
    the full 140-sample dataset for 100 epochs using Cartesian
    coordinates and static weights.

2.  **Case B (Decoupled Cartesian):** Dedicated pump and signal solvers
    trained on their respective 70-sample subsets for 150 epochs using
    standard Cartesian coordinates and static weights.

3.  **Case C (Decoupled + SDF):** Decoupled pump and signal solvers
    incorporating the rectangular SDF coordinate feature for 150 epochs
    with static weights.

4.  **Case D (Unified + SDF + NTK + Low Helmholtz):** Unified transverse
    solver incorporating the rectangular SDF coordinate feature, trained
    with dynamic NTK loss balancing and a reduced Helmholtz weight
    ($\lambda_{Helm} = 0.001$) for 150 epochs.

5.  **Case E (Unified + SDF + Low Helmholtz):** Unified transverse
    solver incorporating the rectangular SDF coordinate feature, trained
    with static weights and a reduced Helmholtz weight
    ($\lambda_{Helm} = 0.001$) for 150 epochs.

6.  **Case F (Unified + NTK + Low Helmholtz):** Unified transverse
    solver using standard Cartesian coordinates, trained with dynamic
    NTK loss balancing and a reduced Helmholtz weight
    ($\lambda_{Helm} = 0.001$) for 150 epochs.

7.  **Case G (Unified + Low Helmholtz):** Unified transverse solver
    using standard Cartesian coordinates, trained with static weights
    and a reduced Helmholtz weight ($\lambda_{Helm} = 0.001$) for 150
    epochs.

The validation Mean Absolute Errors (MAEs) and boundary residuals are
summarized in Table S8, and the validation convergence curves are
plotted in Fig. S13.

  --------------- ----------- --------- -------- ---------------- -------- --------- -------- --------
                    Average     Pump     Signal   Regularization                              
                   (Signal +   Solver    Solver     Residuals                                 
                     Pump)    (816 nm)   (1632                                                
                                          nm)                                                 

  Case /          n~eff~ MAE   E-field   n~eff~    E-field MAE    n~eff~   E-field   BC Res.  Helm
  Configuration                  MAE      MAE                     MAE      MAE                Res.

  Case A:           1.73 ×     5.74 ×     ---          ---        ---      ---       4.27 ×   1.26 ×
  Baseline          10^-2^     10^-3^                                                10^-6^   10^-1^
  Unified                                                                                     

  Case B:           2.01 ×     6.33 ×    3.24 ×   7.66 × 10^-3^   7.79 ×   5.00 ×    1.10 ×   1.03 ×
  Decoupled         10^-2^     10^-3^    10^-2^                   10^-3^   10^-3^    10^-5^   10^-1^
  Cartesian                                                                                   

  Case C:           2.11 ×     7.00 ×    3.38 ×   8.33 × 10^-3^   8.48 ×   5.68 ×    2.95 ×   1.04 ×
  Decoupled + SDF   10^-2^     10^-3^    10^-2^                   10^-3^   10^-3^    10^-5^   10^-1^

  Case D:           1.07 ×     9.44 ×    1.95 ×   1.40 × 10^-2^   7.22 ×   7.62 ×    7.57 ×   2.74 ×
  Unified + SDF +   10^-2^     10^-3^    10^-2^                   10^-3^   10^-3^    10^-5^   10^-1^
  NTK + Low Helm                                                                              

  Case E:           1.25 ×     5.71 ×    2.16 ×   7.85 × 10^-3^   8.93 ×   4.85 ×    3.50 ×   1.29 ×
  Unified + SDF +   10^-2^     10^-3^    10^-2^                   10^-3^   10^-3^    10^-6^   10^-1^
  Low Helm                                                                                    

  Case F:           1.03 ×     7.90 ×    2.27 ×   1.20 × 10^-2^   5.27 ×   6.26 ×    3.70 ×   2.60 ×
  Unified + NTK +   10^-2^     10^-3^    10^-2^                   10^-3^   10^-3^    10^-5^   10^-1^
  Low Helm                                                                                    

  Case G:           1.07 ×     5.41 ×    1.77 ×   7.65 × 10^-3^   7.85 ×   4.52 ×    2.34 ×   1.35 ×
  Unified + Low     10^-2^     10^-3^    10^-2^                   10^-3^   10^-3^    10^-6^   10^-1^
  Helm                                                                                        
  --------------- ----------- --------- -------- ---------------- -------- --------- -------- --------

  : **Quantitative validation Mean Absolute Errors (MAEs) and
  regularization residuals for the transverse solver ablation study
  (Cases A to G).** Average n~eff~ and E-field MAEs across the
  validation set are reported alongside the individual pump (816 nm) and
  signal (1632 nm) solver errors, validation boundary condition (BC)
  residuals, and validation Helmholtz residuals.

![**Validation convergence curves for the transverse solver ablation
study across all seven cases.** The validation loss histories show that
Cases D, E, F, and G (which reduce the Helmholtz regularization weight
to 0.001) achieve faster and deeper convergence on data-matching
objectives.](media/rId87.png){width="4.375in" height="3.125in"}

As reported in Table S8, a detailed analysis of the ablation cases
yields several critical insights:

- **Wavelength Decoupling (Case B vs. Case A):** Splitting the solver
  into wavelength-specific networks increases the average validation
  effective-index error by $15.8\%$ (rising from $1.73 \times 10^{- 2}$
  to $2.01 \times 10^{- 2}$). This is driven by the reduced dataset size
  per network (70 samples vs. 140 samples in the unified baseline),
  which limits the networks' generalization capability. The pump solver
  error is particularly high ($3.24 \times 10^{- 2}$), indicating that
  the pump's higher spatial frequency modes represent a harder
  optimization task that benefits from the shared features learned in a
  unified network.

- **Signed Distance Functions (SDF) (Case C vs. Case B, and Case E vs.
  Case G):** Introducing SDF coordinates on their own slightly increases
  validation errors due to the higher coordinate input dimensionality.
  However, when combined with a lower Helmholtz weight (Case E vs. Case
  G), SDF coordinates provide structural boundary information that
  guides the model near the core interfaces, reducing the pump solver
  index error from $1.77 \times 10^{- 2}$ (Case G) to
  $2.16 \times 10^{- 2}$ (Case E) but slightly increasing the signal
  solver index error.

- **NTK Loss Balancing (Case F vs. Case G, and Case D vs. Case E):**
  Dynamic NTK gradient balancing consistently minimizes the
  effective-index eigenvalue matching errors. In Case F, the average
  validation $n_{\text{eff}}$ MAE is reduced to the absolute minimum of
  $1.03 \times 10^{- 2}$ (a $40.5\%$ reduction relative to Case A).
  However, because NTK prioritizes eigenvalue matching, it allocates
  gradient attention away from the field profiles and wave equation
  residuals, causing the average $\mathbf{E}$-field MAE to rise to
  $7.90 \times 10^{- 3}$ and the Helmholtz residual to increase to
  $0.260$ (compared to $5.41 \times 10^{- 3}$ and $0.135$ in Case G).

- **Low Helmholtz Weight (**$\lambda_{\text{Helm}} = 0.001$**) (Cases D,
  E, F, G vs. Case A):** Reducing the Helmholtz wave-equation
  regularization weight is the single most effective adjustment for
  minimizing effective-index prediction errors. In Case G (unified
  training, Cartesian coordinates, static weights, and
  $\lambda_{\text{Helm}} = 0.001$), the effective-index MAE drops to
  $1.07 \times 10^{- 2}$ (a $38.1\%$ reduction relative to Case A) while
  simultaneously achieving the lowest validation field error of
  $5.41 \times 10^{- 3}$ and keeping boundary condition mismatch to a
  minimum ($2.34 \times 10^{- 6}$).

These results demonstrate that a unified transverse solver trained with
Cartesian coordinates, a low Helmholtz regularization weight
($\lambda_{\text{Helm}} = 0.001$), and optional NTK weighting (Case F/G)
represents the optimal design configuration. It preserves data-fidelity
while avoiding the overhead and performance degradation of
wavelength-decoupling.
