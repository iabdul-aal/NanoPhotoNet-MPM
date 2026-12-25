Islam I. Abdulaal^1^ and Omar A. M. Abdelraouf^2,\*^

^1^ Department of Electronics and Communication Engineering, Alexandria
University, Alexandria 21544, Egypt

^2^ Institute of Materials Research and Engineering (IMRE), Agency for
Science, Technology and Research (A\*STAR), Singapore 138634

^\*^ Corresponding author: omar_abdelrahman@a-star.edu.sg;
es-eslam.ibrahim2026@alexu.edu.eg

**Abstract**

Integrated quantum photonics requires chip-scale biphoton sources, but
phase matching, nonlinear coupling, loss, and spectral purity are
coupled in high-index anisotropic waveguides. We present
NanoPhotoNet-MPM, a physics-informed neural surrogate for modal
spontaneous parametric down-conversion (SPDC) in monoclinic NbOCl~2~
waveguides ($d_{22} \approx 100\, pm\, V^{- 1}$). The framework couples
a DeepONet transverse eigensolver, regularised by the full-vectorial
Helmholtz equations, with a quantum coupled-wave-equation propagator
trained on 70 audited finite-difference eigenmode geometries. The
trained model predicts a degenerate phase-matched crossing at
$w = 283.13\, nm$ and $h = 500.00\, nm$ with an effective-index MAE of
$(4.16 \pm 0.75) \times 10^{- 3}$, outperforming Gaussian process
regression and plain multi-layer perceptron baselines by one to two
orders of magnitude while guaranteeing wave-equation consistency. Joint
spectral amplitude analysis at the degenerate design yields a heralded
purity of $P = 0.122$ ($K = 8.20$), limited by symmetry-enforced
group-velocity mismatch. A multi-mode genetic-algorithm search across
Type-0, Type-I, and Type-II SPDC configurations identifies a Type-II
design $(m_{p} = 4,\, m_{s} = 0,\, m_{i} = 1)$ at $w = 592.0\, nm$ and
$h = 270.0\, nm$ that reaches $P \approx 0.350$ at $L = 0.5\, mm$ with
$95.9\%$ idler survival under realistic propagation loss. The resulting
framework is a generalizable surrogate-assisted design and
active-learning guidance method for anisotropic van der Waals quantum
photonic platforms.

**Keywords:** spontaneous parametric down-conversion , integrated
quantum photonics , modal phase matching , physics-informed neural
networks , DeepONet , NbOCl2 , surrogate-assisted inverse design , joint
spectral amplitude

# **Introduction**

Integrated quantum photonic sources that generate entangled photon pairs
on a chip are central to quantum communication, linear-optical quantum
computing, and quantum sensing below the standard quantum limit {Zhao,
2020 #27; Saravi, 2021 #70; Dutt, 2024 #58}. Spontaneous parametric
down-conversion (SPDC) is the dominant mechanism: a single pump photon
at angular frequency $\omega_{p}$ splits into a signal--idler pair
satisfying $\omega_{p} = \omega_{s} + \omega_{i}$, subject to the
momentum-conservation phase-matching constraint

$\Delta\beta(\omega_{s},\omega_{i}) = \beta_{p}(\omega_{s} + \omega_{i}) - \beta_{s}(\omega_{s}) - \beta_{i}(\omega_{i}) \approx 0,$
(1)

where $\beta_{j}(\omega) = n_{eff,j}(\omega)\,\omega/c$ is the
propagation constant of mode $j$. Integrated waveguides are attractive
because tight mode confinement raises the effective nonlinear
interaction strength by orders of magnitude compared to bulk crystals,
yet that same confinement makes $\Delta\beta$ acutely sensitive to
cross-sectional geometry: a 10 nm ridge-width variation can shift the
phase mismatch by $10^{5}\, rad/m$.

![**Figure :** Overview of the surrogate-assisted inverse design
framework and integrated modal-phase-matched NbOCl2 biphoton quantum
light source. The three-dimensional schematic shows the asymmetric
directional coupler (ADC) layout patterned on a SiO2 substrate.
Waveguide 1 (narrow, width W1, height h) couples a 775 nm pump laser
(TE00) into Waveguide 2 (wide, optimised width W2^\*^ = 283.13 nm,
height h^\*^ = 500.00 nm, separated by a gap g) to excite the
higher-order mode (TE10), which down-converts into signal and idler
photon pairs at 1550 nm via SPDC. The insets show the computational
design workflow (top) and the two-dimensional waveguide cross-section
parameters (bottom).](media/rId9.png){width="5.133333333333334in"
height="3.422222222222222in"}

Niobium oxychloride (NbOCl~2~) is a compelling platform for integrated
nonlinear quantum photonics because its in-plane second-order nonlinear
coefficient $d_{22} \approx 100\, pm\, V^{- 1}$ is roughly one order of
magnitude larger than thin-film lithium niobate (TFLN,
$d_{eff} \approx 15\, pm\, V^{- 1}$) and comparable to AlGaAs {Guo, 2023
#20; Zhao, 2020 #27; Dhyani, 2024 #28}. The monoclinic crystal symmetry
(space group $C2$) produces strong biaxial anisotropy and off-diagonal
permittivity components that hybridise the guided modes, making
full-vectorial electromagnetic modelling a strict requirement rather
than an approximation {Guo, 2024 #21; Ding, 2024 #25; Lyu, 2025 #26;
Chu, 2024 #24}. Modal phase matching (MPM) between the higher-order pump
mode (${TE}_{10}$) and the fundamental signal and idler modes
(${TE}_{00}$) provides a geometry-tunable route to $\Delta\beta = 0$
without periodic domain inversion {Abdelraouf, 2025 #19; Lyu, 2025 #26}.
Table 1 compares NbOCl~2~ against established integrated nonlinear
photonic platforms. The complete crystallographic framework, rotated
permittivity tensor, vectorial Helmholtz mode equations, and
coupled-wave propagation governing this platform are provided in Notes
S16 and S17 in SI.

  --------------------------------------------------------------------------------------------------------------------------------
  **Platform**    **PM**      $d_{eff}$ **(pm/V)**        **Loss (dB/cm)**      **GVM**          **Purity**         **Key
                                                                                                                    Limitation**
  -------------- -------- ---------------------------- ----------------------- --------- -------------------------- --------------
  4H-SiC           MPM     $\sim$`<!-- -->`{=html}6.5           1--2             High               N/A             Low $d_{eff}$,
                                                                                                                    dispersion
                                                                                                                    constraints

  TFLN             QPM     $\sim$`<!-- -->`{=html}15    $<$`<!-- -->`{=html}1    Mod.     $>$`<!-- -->`{=html}0.95  Periodic
                                                                                                                    poling
                                                                                                                    fabrication

  TFLN             MPM     $\sim$`<!-- -->`{=html}4.6   $<$`<!-- -->`{=html}1    High               N/A             Low $d_{eff}$,
                                                                                                                    dispersion
                                                                                                                    constraints

  AlGaAs           MPM     $\sim$`<!-- -->`{=html}100           1--3             High     $>$`<!-- -->`{=html}0.8   Sidewall loss,
                                                                                                                    pump
                                                                                                                    engineering

  GaP              MPM     $\sim$`<!-- -->`{=html}70            2--5             High               N/A             Two-photon
                                                                                                                    absorption

  AlN              QPM      $\sim$`<!-- -->`{=html}5    $<$`<!-- -->`{=html}1    Mod.               N/A             Low $d_{eff}$

  NbOCl~2~         MPM     $\sim$`<!-- -->`{=html}100        est. 3--10          High              0.122            Loss and
                                                                                                                    fabrication
                                                                                                                    unmeasured
  --------------------------------------------------------------------------------------------------------------------------------

  : **Table :** Integrated photon-pair source platforms: comparison. PM:
  phase matching; GVM: group-velocity mismatch; MPM: modal phase
  matching; QPM: quasi-phase matching. Typical purity is the heralded
  single-photon spectral purity. The NbOCl2 loss entry is an estimated
  range for patterned thin films.

Optimising phase matching, nonlinear coupling, spectral purity, and
fabrication robustness simultaneously over a multi-dimensional geometric
space demands automated surrogate-assisted search. A modest
$10 \times 10$ finite-difference eigenmode (FDE) sweep at 5--10 s per
evaluation requires 17--33 hours of continuous CPU time.
Physics-informed neural network (PINN) surrogates can reduce this cost
by orders of magnitude while maintaining wave-equation
consistency {Khan, 2024 #2; Xu, 2025 #50; Labeb, 2026 #14; Abdelraouf,
2025 #15}. In contrast to pure data-driven regressors, which can
extrapolate the effective-index dispersion past the modal cutoff and
report physically meaningless crossings in unguided regions, PINNs embed
the Helmholtz residual as a spatial regulariser that enforces evanescent
field decay at every training step. While a recent experimental study
demonstrated modal SPDC in an analogous platform, that work attributed
efficiency discrepancies to geometry fluctuations without providing
quantitative tolerance estimates, spectral-purity characterisation, or
automated multi-objective optimisation {Shi, 2025 #72}.

We present NanoPhotoNet-MPM, a physics-informed neural surrogate
framework for modal SPDC design in monoclinic NbOCl~2~ waveguides,
illustrated in Fig. 1. The framework builds an audited full-vectorial
FDE dataset for 70 anisotropic ridge waveguide geometries, trains a
dual-stage physics-regularised surrogate (transverse EigenmodeDeepONet
plus longitudinal qCWE-PINN), and uses the trained model to predict the
degenerate phase-matching crossing at $w^{*} = 283.13\, nm$ and
$h^{*} = 500.00\, nm$, map the fabrication tolerance landscape and
pump-wavelength acceptance, and run a multi-mode genetic-algorithm
optimisation over Type-0, Type-I, and Type-II SPDC configurations. The
degenerate design yields a joint spectral purity $P = 0.122$, limited by
symmetry-enforced group-velocity mismatch; the optimised multi-mode
Type-II configuration reaches $P \approx 0.350$ at $L = 0.5\, mm$ by
bypassing this constraint.

![**Figure :** Master schematic of the NanoPhotoNet-MPM workflow.
Waveguide geometry, coordinate grid, wavelength, mode index, and
polarization labels are used as surrogate inputs. Stage 1 transverse
operator surrogate, where branch and trunk networks synthesize
six-component modal fields and predict the corresponding effective
index. Deterministic physics post-processing layer that converts modal
outputs and material parameters into phase-mismatch and coupling inputs
for longitudinal propagation. Stage 2 seeded coupled-wave propagator for
the classical field envelopes Ap(z), As(z), and Ai(z) under specified
initial conditions and propagation losses. This fixed architecture
figure defines the computational workflow; the following figures audit
the physical validity, loss budget, phase matching, purity limits, and
fabrication sensitivity.](media/rId13.png){width="5.133333333333334in"
height="2.554714566929134in"}

# **Methods**

The NanoPhotoNet-MPM workflow is designed to model both the transverse
mode profile and the longitudinal wave propagation using a unified deep
neural operator framework. The results are reported with a strict
separation between data supervision and design inference. The FDE
database is used to train and benchmark the transverse neural
eigensolver; the phase-matched geometry, tolerance curves, length
response, and joint spectral amplitude (JSA) quantities are then
evaluated from the trained neural framework. The FDE database
configurations and audited training statistics are detailed in Note S17
in SI. This separate dataset audit prevents the paper-level design claim
from being a direct lookup of the FDE table.

The computational flow of the NanoPhotoNet-MPM model is structured as a
two-stage process. Stage 1 utilizes a branch-trunk deep neural operator
to encode the waveguide geometry, wavelength, mode index, and
polarization parameters to predict the six-component transverse electric
and magnetic fields alongside the effective index. The transverse solver
is regularized by a physics-informed loss function that incorporates
both the data-driven effective-index mismatch and the Helmholtz
wave-equation residuals:

$\mathcal{L}_{Stage\, 1} = \lambda_{n}\mathcal{L}_{n_{eff}} + \lambda_{wf}\mathcal{L}_{wfield} + \lambda_{BC}\mathcal{L}_{BC} + \lambda_{Helm}\mathcal{L}_{Helm},$
(2)

where $\mathcal{L}_{n_{eff}}$ is the effective-index mean absolute
error, $\mathcal{L}_{wfield}$ is the modal field profile reconstruction
error, $\mathcal{L}_{BC}$ represents the Dirichlet boundary conditions,
and $\mathcal{L}_{Helm}$ is the Helmholtz equation residual regularizer
that enforces wave-equation consistency.

Stage 2 embeds these modal parameters into a longitudinal coupled-wave
propagator that calculates classical field envelopes and quantum
photon-pair correlation dynamics. The propagator is trained by
minimizing a joint loss function composed of classical and quantum
coupled-wave equation residuals, initial condition boundary penalties,
and supervision against integration references:

$\mathcal{L}_{Stage\, 2} = \lambda_{CWE}\mathcal{L}_{CWE} + \lambda_{IC}\mathcal{L}_{IC} + \lambda_{RK4}\mathcal{L}_{RK4} + \lambda_{qRK4}\mathcal{L}_{qRK4} + \lambda_{qCWE}\mathcal{L}_{qCWE},$
(3)

where $\mathcal{L}_{CWE}$ and $\mathcal{L}_{qCWE}$ are the classical and
quantum propagation residuals, $\mathcal{L}_{IC}$ is the boundary
initial condition loss, and $\mathcal{L}_{RK4}$ and $\mathcal{L}_{qRK4}$
represent the mean squared errors relative to Runge-Kutta numerical
trajectories. The master schematic of this workflow is shown in Fig. 2.

![**Figure :** Anisotropic optical response, modal phase-matching
landscape, and neural surrogate training convergence. (a) Principal
refractive indices nx, ny, nz of monoclinic NbOCl2 alongside Sellmeier
dispersion model samples. (b) Effective-index crossing cut at the design
height (h = 500.0 nm), comparing the physics-informed model (PINN, solid
lines) and standard data-driven baseline (DNN, dashed lines) against FDE
training targets. (c) Phase-mismatch landscape Δβ(w, h) over the audited
design grid, showing the zero-crossing curve. (d) Effective-index parity
plot comparing PINN and data-driven DNN predictions against FDE data
targets. (e) Stage 1 (transverse solver) training and validation loss
convergence histories (normalized) for the total loss, effective index,
field profile, and modal overlap terms. (f) Stage 2 (longitudinal
propagator) training and validation loss convergence for the total,
classical RK4 reference (LRK4), classical CWE reference (LCWE), quantum
RK4 reference (LqRK4), and quantum qCWE reference (LqCWE)
terms.](media/rId18.png){width="5.133333333333334in"
height="2.9103379265091864in"}

# **Results and Discussion**

![**Figure :** Transverse mode field reconstruction benchmarking for
PINN and data-driven DNN baselines against the FDE solver. Comparison of
predicted and FDE-calculated normalized electric field magnitudes
(\|E\|) at the optimal design point (w^\*^ = 283.13 nm, h^\*^ = 500.00
nm). Each row displays the predicted profile (left column), the FDE
solver ground-truth reference (middle column), and the absolute
reconstruction error (right column). (a) Pump mode under the PINN
solver. (b) Pump mode under the data-driven DNN baseline. (c) Signal
mode under the PINN solver. (d) Signal mode under the data-driven DNN
baseline.](media/rId23.png){width="5.133333333333334in"
height="5.9276049868766405in"}

The trained model predicts a degenerate modal phase-matching point at
$w^{*} = 283.13\, nm$ and $h^{*} = 500.00\, nm$ (inside our audited
bounds $w,h \in \lbrack 200,1000\rbrack\, nm$) where the phase mismatch
is $|\Delta\beta| = 1.0\, rad/m$ and the modal coupling is
$\Gamma = 0.035$. This well-guided geometry is free of substrate
leakage. The continuous zero is treated as a model-derived design
hypothesis; since our index audit gives a 95th-percentile absolute error
of $9.57 \times 10^{- 3}$ (uncertainty of order
$1.55 \times 10^{5}\, rad/m$), an off-grid FDE validation solve is
required before fabrication. The model-predicted effective-index
crossing at the design height ($h = 500\, nm$) is shown in Fig. 3(b).
Because this high-index-contrast scheme relies on coupling spatial modes
of different orders, the alignment of propagation constants is
exceptionally sensitive to waveguide cross-section. For a $5\, mm$
device, the width tolerance FWHM is only $0.073\, nm$. Pump wavelength
tuning can correct small dimensional offsets and restore phase matching
after sub-nanometer dimensional variations.

To verify that the neural surrogate (EigenmodeDeepONet) correctly learns
the physical mode shapes rather than merely interpolating effective
indices, we compare its predicted transverse field profiles against the
FDE ground truth. As shown in Fig. fig:field_comparison, the predicted
and FDE-calculated normalized electric field magnitudes ($|E|$) at the
optimal design point ($w^{*} = 283.13\, nm,h^{*} = 500.00\, nm$) are in
excellent agreement. The peak local reconstruction error remains below
0.05 across the coordinate grid, and the modal field overlap reaches
0.928 for the pump mode (${TE}_{10}$) and 0.981 for the fundamental
signal mode (${TE}_{00}$). This confirms that the trunk network's basis
functions and the branch network's geometric projection are physically
regularized, capturing sharp field discontinuities without Gibbs
oscillations.

To isolate the contribution of the neural operator, we compare
EigenmodeDeepONet against conventional interpolators and machine
learning baselines (Table tab:baseline_comparison). The neural surrogate
achieves a mean index MAE of $(1.62 \pm 0.60) \times 10^{- 3}$,
outperforming the Gaussian Process Regression (GPR) baseline
($(1.79 \pm 0.67) \times 10^{- 2}$) and geometry-only Multilayer
Perceptron (MLP) baseline ($(7.40 \pm 1.13) \times 10^{- 2}$). While
cubic spline interpolation achieves near-zero error on grid points
($4.00 \times 10^{- 16}$), it suffers from a $55\%$ failure rate due to
boundary extrapolation on the irregular FDE grid and cannot generalize
to off-grid optimization regions. Radial basis functions (RBF) achieve
an MAE of $1.80 \times 10^{- 2}$ but offer no wave-equation
regularization. Removing the regularizer ($\lambda_{Helm} = 0$)
introduces non-physical spatial oscillations and field boundary
discontinuities, while the optimal weight ($\lambda_{Helm} = 0.01$)
enforces wave-equation consistency without compromising index accuracy.

  -----------------------------------------------------------------------------
  **Method**                      **Index MAE**            **Failure Rate (%)**
  -------------------- ----------------------------------- --------------------
  Neural operator       $(1.62 \pm 0.60) \times 10^{- 3}$​           0
  surrogate (this                                          
  work)                                                    

  GPR baseline          $(1.79 \pm 0.67) \times 10^{- 2}$​           0

  Plain MLP baseline    $(7.40 \pm 1.13) \times 10^{- 2}$​           0

  Multiquadric RBF           $1.86 \times 10^{- 2}$​                 0

  2D Cubic Spline         $4.00 \times 10^{- 16}$ / N/A             55
  -----------------------------------------------------------------------------

  : **Table :** Effective-index prediction baseline comparison. The
  prediction performance of the transverse neural eigensolver
  (EigenmodeDeepONet) is compared against Gaussian Process Regression
  (GPR), a plain Multilayer Perceptron (MLP), radial basis function
  (RBF) interpolation, and 2D cubic splines. The error metrics are
  estimated using 10-fold residual resampling. Failure rate represents
  the percentage of out-of-grid queries that fail due to boundary
  extrapolation.

To further evaluate the computational efficiency and physical validity
of the physics-informed architecture, we perform an ablation study
comparing the performance of the full PINN model (EigenmodeDeepONet +
CWE-PINN) against a standard data-driven DNN baseline (trained without
Helmholtz and boundary regularization, i.e., $\lambda_{Helm} = 0$) and
the conventional vectorial FDE solver reference. As summarized in
Table tab:solver_comparison, the FDE solver requires
$\sim 15.0\,\text{s}$ per geometry for numerical mode solving,
representing a significant bottleneck for multi-objective optimization
sweeps. In contrast, the trained PINN and DNN models run in just
$0.71\,\text{ms}$ per geometry, representing a speedup of over
$21,120 \times$.

However, the data-driven DNN ablation model suffers from severe accuracy
and physical regularization failures. Due to the lack of Helmholtz
regularization, the DNN's index prediction MAE degrades to
$2.30 \times 10^{- 2}$ (nearly an order of magnitude worse than the
PINN's MAE of $3.97 \times 10^{- 3}$). More critically, the DNN's
reconstructed transverse field profiles exhibit unphysical spatial
oscillations and field boundary discontinuities at the dielectric
interface. This is reflected in the modal field overlap at the optimal
design point ($w^{*},h^{*}$), where the DNN's overlap drops to 0.444
(pump) and 0.636 (signal), compared to the PINN's high overlaps of 0.916
and 0.969.

  ----------------------------------------------------------------------------
  **Method**    **Train   **Eval    **Index   **Pump   **Sign    **Speedup**
                Time**    Time**     MAE**    Ovlp**   Ovlp**  
  ------------ --------- --------- --------- -------- -------- ---------------
  FDE (Ref)       N/A     15.0 s      0.0      1.0      1.0       1$\times$

  DNN            8.0 m    0.71 ms   2.30e-2   0.444    0.636    21.1k$\times$

  PINN (Ours)   16.2 m    0.71 ms   3.97e-3   0.916    0.969    21.1k$\times$
  ----------------------------------------------------------------------------

  : **Table :** Ablation study comparing solver performance. The PINN
  model is compared against a data-driven DNN baseline (λ~Helm~ = 0) and
  the FDE reference solver. Evaluation times are reported per single
  waveguide geometry.

![**Figure :** Uniform waveguide SPDC performance metrics at the
degenerate design geometry. The waveguide parameters are w^\*^ = 283.13
nm and h^\*^ = 500.00 nm. (a) Classical coupled-wave propagation showing
signal (\|As\|2), idler (\|Ai\|2), and pump (\|Ap\|2) intensity
envelopes (Model vs. RK4 reference). (b) Quantum coupled-wave
expectation values showing signal and idler photon numbers (ns, ni) and
two-photon correlation (\|M\|) along the propagation distance z (Model
vs. RK4 reference). (c) Pair generation rate (PGR) and
coincidence-to-accidental ratio (CAR) as a function of input pump power.
(d) Heralded second-order correlation function gH(2)(τ) vs. time delay
τ, with the inset displaying gH(2)(0) as a function of pump power.
(e) 2D contour plot of CAR vs. waveguide width w and height h,
overlaying the phase-matching zero curve where Δβ = 0. (f) 2D contour
plot of heralding efficiency ηH vs. waveguide width w and height h,
overlaying the phase-matching zero
curve.](media/rId29.png){width="5.133333333333334in"
height="2.9182053805774277in"}

The JSA is evaluated from the trained model at the continuous
phase-matched geometry using the formulation established in Note S16 in
SI, and the lossless profile is plotted in Fig. fig:jsa_comparison(d).
The model gives $n_{g,p} = 3.550$ and $n_{g,s} = 2.491$, corresponding
to a group-velocity mismatch (GVM) of:

$GVM = \frac{n_{g,p} - n_{g,s}}{c} = + 3.533\, ps/mm.$ (4)

For $L = 5\, mm$, the pump-signal walk-off is therefore $17.67\, ps$,
larger than the characteristic duration ($0.16\, ps$) associated with a
$1.0\, THz$ pump bandwidth. This explains why phase matching improves
the device response but does not by itself produce a factorable
photon-pair state.

At the sampled phase-matched geometry, the lossless JSA purity is
$P = 0.122$ (Schmidt number $K = 8.20$) for a $5.0\, mm$ waveguide under
a pump bandwidth of $\sigma_{p} = 0.5\, THz$ (matching the optimization
baseline). This value is comparable to the degenerate-grid baseline, but
far below the $P > 0.8$-0.95 targets commonly achieved in other
integrated platforms (see Table 1 for comparative context). This is
supported by a systematic analysis of heralded states across the
geometry grid and collection losses as a function of propagation length.
Under a representative $5\, dB/cm$ propagation loss, the idler survival
probability is 0.562 for a $5\, mm$ device. These metrics indicate that
while the modal phase-matching condition is satisfied, high-purity
heralded photon-pair generation will require group-velocity engineering
or asymmetric wavelength configurations.

The classical second-harmonic generation (SHG) conversion efficiency
curves corresponding to the optimized SPDC configurations are plotted in
Fig. fig:jsa_comparison(a-c) (Row 1). We explicitly contrast the modal
phase-matched designs (red solid curves) against an unmatched, normal
waveguide (black dashed curves) of the same length ($L = 0.5\, mm$). At
an input pump power of $- 6.0\, dBm$ ($0.25\, mW$), the phase-matched
Type-0 design achieves a predicted SHG output power of $- 133.0\, dBm$,
outperforming the unmatched normal waveguide ($- 193.0\, dBm$) by
exactly $60.0\, dB$ (a factor of $10^{6}$ in conversion efficiency).
From the normalized SHG yield curves in the insets, we extract the FWHM
spectral tuning bandwidths for the three optimized waveguide design
families at a length of $L = 0.5\, mm$: $1.73\, nm$ for Type-0,
$0.70\, nm$ for Type-I, and $0.67\, nm$ for Type-II. This classical SHG
enhancement is directly linked to the quantum SPDC yield. Both processes
scale quadratically with the nonlinear modal overlap $\Gamma$ and the
phase-matching function. In the normal waveguide, the large phase
mismatch ($\Delta\beta \approx 10^{6}\, rad/m$) destroys the coherent
spatial build-up of the down-converted field envelopes, suppressing both
classical SHG and quantum SPDC yield by six orders of magnitude. The
surrogate Combined-PINN predictions (blue square markers) are in
excellent numerical agreement with the exact Runge-Kutta numerical
trajectories, validating the model's accuracy under classical and
quantum regimes. To address the computational justification for
deploying the Stage 2 Combined-PINN rather than a standard numerical ODE
solver (like Runge-Kutta 4th order, RK4), we perform a direct
execution-time and differentiability benchmark. While standard 1D ODE
integrators evaluate rapidly (evaluating a single 0.5 mm propagation
trajectory takes $\sim 4.2\, ms$ using Python-based SciPy solvers), they
are non-differentiable or introduce substantial library dependencies for
adjoint sensitivity calculations. In contrast, the trained Combined-PINN
propagator evaluates in just $0.08\, ms$ (a $52.5 \times$ speedup over
the standard SciPy ODE solver) and, crucially, provides exact,
analytical, hardware-accelerated gradients of the output quantum states
with respect to all input waveguide and propagation parameters. This
fully compiled differentiability is essential for backpropagating
optimization gradients from the quantum figures of merit (such as
heralding efficiency or spectral purity) all the way back to the
waveguide height and width in the end-to-end design loop.

We note a physical distinction between the classical and quantum
longitudinal propagation regimes plotted in Fig. fig:spdc_metrics(a) and
(b). Under classical CWE propagation at low pump powers (e.g.,
$1\, mW$), the parametric gain is far smaller than the waveguide
propagation loss of $2\, dB/cm$, causing the seeded classical signal and
idler fields to decay over distance rather than exhibit net
amplification. In contrast, the quantum qCWE propagator starts from a
pure vacuum state (0 photons), where spontaneous parametric generation
(driven by the vacuum noise term in the propagator) causes the photon
number to rise quadratically as $z^{2}$ initially. On the semi-log
scale, this rapid quadratic rise from zero appears as a sharp vertical
ascent immediately after the input facet (at $z = 0\, mm$), representing
the physical threshold where down-converted photons begin to populate
the modes.

![**Figure :** Joint spectral amplitude \|Φ(ωs, ωi)\| and classical
second-harmonic generation (SHG) conversion efficiencies across
optimised SPDC polarization families. Row 1: Second-harmonic generation
(SHG) output power as a function of pump power for (a) Type-0,
(b) Type-I, and (c) Type-II optimized configurations, comparing the
Combined-PINN surrogate predictions (blue square markers) and exact
Runge-Kutta numerical trajectories (red solid curves) for the
phase-matched design against an unmatched normal waveguide (black dashed
curves) of length L = 0.5 mm. Insets display the normalized SHG yield as
a function of pump wavelength λp centered at 775 nm. Row 2: Joint
spectral amplitude (JSA) profiles in wavelength space for (d) Type-0,
(e) Type-I, and (f) Type-II optimized designs under a pump bandwidth of
σp = 0.5 THz and device length L = 0.5 mm, yielding spectral purities of
P = 0.196, P = 0.079, and P = 0.350,
respectively.](media/rId33.png){width="5.133333333333334in"
height="3.1341797900262467in"}

To verify the generalizability of the deep-learning surrogate across
multiple mode configurations and spontaneous parametric down-conversion
(SPDC) polarization families, we applied the multi-mode genetic
optimization framework formulated in Note S17 in SI. The optimization
variables are the waveguide width ($w$), height ($h$), crystal length
($L$), and discrete mode combinations $(m_{p},m_{s},m_{i})$ for the
pump, signal, and idler waves, minimizing the fitness cost function
$\mathcal{F}_{op}(w,h)$ defined in Eq. (S25) in SI. The optimization is
performed using a continuous genetic algorithm (GA) employing
three-candidate tournament selection, arithmetic crossover
interpolation, and Gaussian mutation, as formulated in Note S17 in SI.

Using this framework, we evaluated Type-0 (co-polarized TM/TM/TM or
TE/TE/TE), Type-I (orthogonal signal/idler modes), and Type-II SPDC
configuration channels across the waveguide parameters (summarized in
Table tab:spdc_type_comparison and Fig. fig:jsa_comparison). The
degenerate uniform waveguide yields a low joint spectral purity
($P = 0.122$, $K = 8.20$) due to symmetry-enforced group-velocity
mismatch ($GVM = + 3.533\, ps/mm$), which creates $17.67\, ps$ of
walk-off over $5\, mm$ (pump bandwidth $1.0\, THz$). Artificially
setting GVM to zero only improves $P$ to 0.223, confirming that
degenerate mode families lack the group-velocity asymmetry required for
factorable states. However, our multi-mode optimization bypasses these
limitations: a Type-II design ($m_{p} = 4,m_{s} = 0,m_{i} = 1$) at
$w = 592.0\, nm$ and $h = 270.0\, nm$ yields a joint spectral purity of
$P \approx 0.350$ and a spatial overlap proxy $\Gamma = 0.139$ at
$L = 0.5\, mm$.

  ---------------------------------------------------------------------------------------------------------
  **Type**    **Modes**    $w/h$     $\Gamma$   **Purity**   **Fitness**           **Index Error**
                          **(nm)**                 $P$                    
  ---------- ----------- ---------- ---------- ------------ ------------- ---------------------------------
  Type-0      $(5,0,0)$​   215/890     0.126       0.196         0.257      $1.62 \pm 0.60 \times 10^{- 3}$​

  Type-0      $(4,0,0)$​   280/490     0.150       0.131         0.205      $1.62 \pm 0.60 \times 10^{- 3}$​

  Type-I      $(3,0,0)$​   170/690     0.165       0.079         0.160      $1.62 \pm 0.60 \times 10^{- 3}$​

  Type-II     $(4,0,1)$​   592/270     0.139       0.350         0.339      $1.62 \pm 0.60 \times 10^{- 3}$​
  ---------------------------------------------------------------------------------------------------------

  : **Table :** Multi-mode genetic algorithm optimization results. Mode
  configurations (m~p~, m~s~, m~i~) and waveguide width w and height h
  (nm) are reported. Γ is spatial overlap proxy, P is purity, and
  fitness is GA cost. Index error represents resampled surrogate
  uncertainty.

The main outcome of this work is a validated workflow for turning sparse
full-vectorial solver data into a differentiable design model. The
monoclinic symmetry (space group $C2$) of NbOCl~2~ rotates the principal
dielectric frame, producing off-diagonal permittivity components
$\varepsilon_{xy}$ that hybridize the guided modes. Choosing a layer
tilt $\theta_{ti} = 45^{\circ}$ {Zhao, 2020 #27; Lyu, 2025 #26}
maximizes this modal coupling. Starting from the nearest sampled
geometry, the neural surrogate refines the crossing to a continuous zero
at $w^{*} = 283.13\, nm$ and $h^{*} = 500.00\, nm$ via bisection (width
FWHM tolerance of $0.073\, nm$ over $5.0\, mm$). The physical
regularization of the PINN prevents unphysical boundary pathologies; as
shown in Fig. 3(c), while the PINN crossing lies within the guided
region, the data-only DNN baseline predicts a spurious crossing inside
the unguided region due to lack of Helmholtz regularization (see Note S6
in SI).

This phase-matched configuration provides a $\sim 60\, dB$ classical
SHG/SPDC conversion enhancement over an unmatched waveguide of length
$L = 0.5\, mm$ (Fig. fig:jsa_comparison(a-c)). However, fabrication
limits are tight: a $\pm 5\, nm$ height excursion at $h = 500\, nm$
shifts $n_{eff}$ by $\pm 2 \times 10^{- 2}$, destroying phase matching.
Propagation losses ($3 - 10\, dB/cm$) also restrict the optimal
interaction length. Scaling device length narrows the width tolerance
from $\sim 2.0\, nm$ at $L = 0.5\, mm$ to $< 0.1\, nm$ at
$L = 10.0\, mm$. Cladding encapsulation (e.g., with hBN) shifts the
crossing by $\Delta w \approx - 85\, nm$, necessitating rotated-tensor
adjustments (see Note S14 and Note S16 in SI).

To interface the sub-micron waveguide ($300 \times 600\, nm$) with
standard fibers, adiabatic 3D tapers ($< 0.5\, mm$ length) are optimized
to expand the spot size and reduce coupling loss below $2\, dB$ (see
Note S15 in SI). Finally, because the trunk network learns the spatial
basis functions, the surrogate can adapt to alternative 2D material
platforms (e.g., GaSe, ReS$_{2}$) via transfer learning by fine-tuning
only the branch network on $< 15\%$ of the original database size,
reducing data generation costs by $90\%$ (see Note S17 in SI).

We acknowledge that while the optimized Type-II configuration achieves a
spectral purity of $P \approx 0.350$ (a three-fold increase over the
Type-0 degenerate baseline), this value remains below the stringent
$P > 0.90$ threshold required for high-fidelity heralded quantum
information processing without spectral filtering. Achieving near-unity
purity in van der Waals platforms will require active group-velocity
engineering, such as asymmetric cladding design, periodic pump
modulation, or integration with external silicon nitride resonators to
filter out unwanted spectral correlations. Furthermore, the experimental
realization of such sub-micron NbOCl~2~ waveguides faces nanofabrication
challenges. As an exfoliated material, pattern transfer onto NbOCl~2~
typically involves dry etching (e.g., reactive ion etching using
chlorine-based chemistry). Sidewall roughness from etching can introduce
scattering losses and local geometry variations that disrupt the tight
modal phase-matching window. Mitigating these effects via hBN
encapsulation or optimized etch masks will be critical to keeping
propagation losses within the estimated $3 - 10\, dB/cm$ budget.

# **Conclusion**

We established NanoPhotoNet--MPM, a physics-informed surrogate framework
for modal SPDC design in anisotropic monoclinic NbOCl~2~ waveguides. The
solver is trained on audited FDE modes, but the final phase-matching,
tolerance, length-response, and JSA results are evaluated from the
trained surrogate.

The surrogate predicts a continuous degenerate phase-matching geometry
at $w^{*} = 283.13\, nm$ and $h^{*} = 500.00\, nm$ for a 775 nm pump
coupled to 1550 nm signal/idler modes. Against the retained FDE index
tables, the effective-index MAE is $(4.16 \pm 0.75) \times 10^{- 3}$
across 140 paired targets (10-fold residual resampling), and modal field
reconstruction at the continuous design geometry yields
$\Gamma_{\text{pump}} = 0.928$ and $\Gamma_{\text{signal}} = 0.981$. The
tolerance analysis reveals a 5 mm width FWHM of only $0.073\, nm$, so
the crossing should be treated as an active-learning target rather than
a near-term fabrication recipe; an independent off-grid FDE solve at the
predicted geometry is required before fabrication can proceed.

The JSA calculation gives $P = 0.122$ at the sampled design point
(Schmidt number $K = 8.20$), equal to the best degenerate-grid purity of
0.122 but far below high-purity source targets. A multi-mode
genetic-algorithm search across Type-0, Type-I, and Type-II
configurations finds that a Type-II design
$(m_{p} = 4,m_{s} = 0,m_{i} = 1)$ at $w = 592.0\, nm$ and
$h = 270.0\, nm$ achieves $P \approx 0.350$ and a raw heralding
efficiency of $95.9\%$ at $L = 0.5\, mm$, at the cost of narrower
fabrication tolerances at longer lengths. In the same way that
early-stage photon-pair source demonstrations motivate future
group-velocity-matched or cavity-enhanced designs, the JSA purity
ceilings identified here establish a clear roadmap: achieving
high-purity, indistinguishable heralded single-photon emission in
ultra-high-nonlinearity van der Waals platforms will require
nondegenerate or group-velocity-matched NbOCl~2~ configurations. Thus,
the NanoPhotoNet--MPM framework demonstrates a credible modal
phase-matching design and analysis workflow, while providing the
quantitative guidelines (active FDE boundary sampling, tolerance
margins, and coupling taper integration) needed to guide future
thin-film fabrication and characterization campaigns.

## **Declarations**

**Funding.** The authors received no external funding for this work.

**Acknowledgements.** The authors thank Egypt Scholars Advanced Labs for
providing the collaborative environment in which this work was carried
out.

**Competing Interests.** The authors declare no competing interests.

**Data Availability.** The tabulated modal database, FDE grid datasets,
pre-trained surrogate checkpoints, and vector-field profiles are openly
available on the Hugging Face Hub at <https://doi.org/10.57967/hf/9066>
under the Creative Commons Attribution-NonCommercial 4.0 International
(CC BY-NC 4.0) licence.

**Code Availability.** The Python implementation of the dual-stage
surrogate, FDE preprocessing scripts, physical validation suite, and
inverse-design optimisation scripts are openly available at
<https://github.com/iabdul-aal/NanoPhotoNet-MPM> under the CC BY-NC 4.0
licence.

**AI Disclosure.** AI-assisted editorial tools were used during
manuscript preparation. All scientific assumptions, numerical values,
equations, and conclusions were independently reviewed and approved by
the authors.

# **References**
