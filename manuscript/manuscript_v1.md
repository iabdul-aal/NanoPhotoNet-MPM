**Abstract**. Integrated quantum photonics require chip-scale biphoton
sources, but phase matching, nonlinear coupling $\Gamma$, loss, and
spectral purity are coupled in high-index anisotropic waveguides. We
present NanoPhotoNet-MPM, a physics-informed neural surrogate for modal
spontaneous parametric down-conversion (SPDC) in monoclinic NbOCl~2~
waveguides ($d_{22} \approx 100\, pm\, V^{- 1}$). The framework couples
a DeepONet transverse eigensolver with a coupled-wave-equation neural
propagator. The trained model predicts a degenerate phase-matched
crossing at $w = 283.21\, nm$ and $h = 500.00\, nm$, serving as a
model-derived design hypothesis. The surrogate achieves a 10-fold
residual resampling effective-index MAE of
$(4.16 \pm 0.75) \times 10^{- 3}$, outperforming Gaussian Process and
MLP baselines while guaranteeing wave-equation consistency. We formulate
a multi-mode SPDC optimization framework evaluating Type-0, Type-I, and
Type-II configurations. Joint-spectral-amplitude analysis shows that the
degenerate uniform waveguide yields a low purity of $P = 0.122$
($K = 8.18$), rendering it unsuitable for high-fidelity heralded
single-photon applications. Consequently, we position the multi-mode
Type-II design $(m_{p} = 4,m_{s} = 0,m_{i} = 1)$ as the primary design
target, which achieves $P \approx 0.350$ at $L = 0.5\, mm$ by bypassing
these symmetry constraints. The resulting workflow is a generalizable
design and active-learning guidance method for anisotropic van der Waals
quantum photonics.

**Keywords**. spontaneous parametric down-conversion; integrated quantum
photonics; modal phase matching; physics-informed neural networks;
physics-informed DeepONet; NbOCl~2~; surrogate-assisted inverse design;
joint spectral amplitude; van der Waals photonics.

# **Introduction**

The generation of entangled photon pairs on an integrated chip underpins
quantum communication, linear-optical quantum computing, and sensing
below the standard quantum limit \[1-3\]. In spontaneous parametric
down-conversion (SPDC), a single pump photon at angular frequency
$\omega_{p}$ splits into a signal-idler pair satisfying energy
conservation $\omega_{p} = \omega_{s} + \omega_{i}$. Momentum
conservation imposes the phase-matching constraint:

$$\Delta\beta(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i}) = \beta_{p}(\omega_{s} + \omega_{i}) - \beta_{s}(\omega_{s}) - \beta_{i}(\omega_{i}) \approx 0,\mspace{9mu}\mspace{9mu}$$

where $\beta_{j}(\omega) = n_{ef,j}(\omega)\,\omega/c$ is the
propagation constant of mode $j$. Integrated waveguides are compelling
here because tightly confined modes raise the effective nonlinear
interaction strength by orders of magnitude compared to bulk
crystals \[4, 5\]. That same confinement, however, makes $\Delta\beta$
acutely sensitive to cross-sectional geometry: a 10 nm ridge-width
change can shift the phase mismatch by $10^{5}\, m^{- 1}$.

![](media/image1.png){width="5.833333333333333in"
height="3.888888888888889in"}

Figure 1: Overview of the surrogate-assisted inverse design framework
and integrated modal-phase-matched NbOCl2 biphoton quantum light source.
The 3D schematic illustrates the asymmetric directional coupler (ADC)
layout patterned directly on a SiO2 substrate block (no cladding).
Waveguide 1 (narrow, W1 = 150 nm, height H1 = 500 nm) starting at the
left input facet couples a 775 nm pump laser (TE00) into Waveguide 2
(wide, constant width W2^\*^ = 283.21 nm, height H2 = 500 nm, gap g =
100 nm) to excite the higher-order mode (TE10), which subsequently
down-converts into signal and idler photon pairs at 1550 nm via
spontaneous parametric down-conversion (SPDC). The top block diagrams
outline the computational design workflow: (1) laser input pump,
(2) machine-learning selected SPDC mode configurations, (3) asymmetric
directional coupler design variables (L1, W1, g), and (4) modal
phase-matched SPDC physics. The bottom insets display a material legend
(left) and the 2D waveguide cross-section parameters (middle) defining
the optimization geometry.

Among emerging platforms, niobium oxychloride (NbOCl~2~) is particularly
striking. This layered van der Waals crystal carries a giant in-plane
second-order nonlinear coefficient
$d_{22} \approx 100\, pm\, V^{- 1}$ \[6\], which is roughly one order of
magnitude larger than thin-film lithium niobate (TFLN,
$d_{ef} \approx 15\, pm\, V^{- 1}$) \[1, 7\] and comparable to AlGaAs.
The monoclinic symmetry (space group $C2$, no. 5) produces strong
biaxial anisotropy, and in-plane crystal tilt mixes transverse
polarization components, making full-vectorial modeling
non-negotiable \[8-12\]. Modal phase matching (MPM) between the
higher-order pump mode (${TE}_{10}$) and the fundamental signal/idler
modes (${TE}_{00}$) offers a geometry-tunable route to $\Delta\beta = 0$
without periodic poling \[13, 14\]. Table 1 situates NbOCl~2~ against
established integrated platforms; layered van der Waals crystals more
broadly represent an increasingly active frontier in integrated
nonlinear and quantum photonics \[3, 14\].

  ---------------------------------------------------------------------------------------------
  **Platform**    **PM**   **d~ef~**   **Loss**    **GVM**   **Purity**  **Key Limitation /
                                                                         Interpretation**
  -------------- -------- ----------- ----------- --------- ------------ ----------------------
  4H-SiC           MPM        6.5         1-2       High        N/A      Low d~ef~, dispersion
                                                                         constraints

  TFLN             QPM        15          \<1       Mod.       \>0.95    Poling fab., mature GV
                                                                         engineering

  AlGaAs           MPM        100         1-3       High       \>0.8     Sidewall loss,
                                                                         modal/pump engineering

  GaP              MPM        70          2-5       High        N/A      TPA

  AlN              QPM         5          \<1       Mod.        N/A      Low d~ef~

  NbOCl~2~         MPM        100      est. 3-10    High       0.123     Loss/fab. unmeasured;
                                                                         model-derived
                                                                         hypothesis at grid
                                                                         boundary
  ---------------------------------------------------------------------------------------------

  : Table 1: Integrated photon-pair source platforms: comparison. PM:
  phase matching; GVM: group-velocity mismatch; MPM: modal phase
  matching; QPM: quasi-phase matching. Typical purity represents
  heralded single-photon spectral purity. The NbOCl2 loss entry is an
  estimated range for patterned thin films, not a direct measurement.

Optimizing phase matching, vectorial nonlinear coupling $\Gamma$,
spectral purity, and fabrication robustness simultaneously over a
multi-dimensional geometric space is a problem that brute-force
numerical sweeps handle poorly \[15-17\]. A modest 5D FDE sweep
($10 \times 10 \times 10 \times 2 \times 6 = 12,000$ points) at 5-10
seconds per evaluation demands 17-33 hours of continuous CPU time.
Machine-learning surrogates \[18-21\] can amortize this cost, but not
all surrogates are equal in their physical fidelity. Physics-informed
neural networks (PINNs), which embed PDE residuals directly into the
training objective, have been validated for waveguide and Multiphysics
problems \[22-26\] and provide physics-consistency checks that pure data
surrogates cannot. Table 2 captures this landscape: the
physics-regularized surrogate we adopt occupies a practical middle
ground: it is differentiable and fast like a data surrogate but anchored
to wave-equation residuals in a way that pure regression models are not.

  -------------------------------------------------------------------------------
  **Method**      **Cost**   **Diff.**    **Rigour**    **Key Limitation**
  -------------- ---------- ----------- --------------- -------------------------
  Sweeps            High        No           Exact      Dimension limit

  Adjoint           Mod.        Yes          Exact      Local minima

  Data Surr.        Low         Yes          None       Physics violation

  PINN Surr.        Low         Yes       Semi-exact    Optimization cost
  -------------------------------------------------------------------------------

  : Table 2: Comparison of computational design paradigms.

Once trained ($\approx 15$ minutes on a single CPU), a single forward
pass takes under 1 ms, and a genetic-algorithm optimization of 30
candidates over 20 generations completes in under 1 second, representing
over five orders of magnitude acceleration compared to the equivalent
direct FDE sweep. In our transverse solver, the Helmholtz residual acts
as a spatial regularized (confirmed by ablation), while the longitudinal
propagator is trained against RK4 trajectories and used here for
differentiable design integration, not as a standalone ODE solver.

Despite NbOCl~2~'s exceptional nonlinearity, three practical challenges
bound this work: (1) *material limitations*, where published
measurements lack directly reported propagation loss or a
patterned-waveguide process window; (2) *methodological constraints*,
where a differentiable surrogate accelerates continuous design searches
but must remain tied to audited, full-vectorial data provenance; and (3)
 *physical coupling*, since anisotropic tensor rotation and modal field
overlap must both be retained when evaluating the phase-matching
condition. We therefore frame the present work as a material-specific,
model-first workflow for continuous modal phase-matching studies, not as
a general replacement for established inverse-design or PINN solvers.
While recent experimental work has demonstrated modal SPDC in other
platforms \[27\], those studies relied on manual effective-index sweeps
without spectral-purity characterization, tolerance quantification, or
automated multi-objective optimization.

To address these gaps, we present NanoPhotoNet-MPM. First, we build an
audited full-vectorial FDE dataset for anisotropic ridge waveguides,
retaining 70 guided pump-signal geometry pairs from 100 simulated
cross-sections. Second, we implement a physics-regularized surrogate
combining a transverse operator-learning eigensolver with a longitudinal
coupled-wave propagator. Third, we use the trained model to map the
phase-matching crossing, tolerance landscape, pump-wavelength
acceptance, length response, and joint spectral amplitude. Finally, we
run a multi-mode optimization over Type-0, Type-I, and Type-II SPDC
configurations. The degenerate uniform configuration yields a JSA purity
of $P = 0.027$, limited by symmetry-enforced group-velocity mismatch;
the optimized multi-mode Type-II design overcomes this bottleneck to
reach $P \approx 0.350$ at $L = 0.5\, mm$.

# **Physical Background and Mathematical Formulation**

## **Monoclinic Crystallography and Dielectric Frame Transformation**

Niobium oxychloride (NbOCl~2~) crystallizes in the monoclinic system,
space group $C2$ (No. 5), with bulk lattice parameters
$a = 13.53\,\text{Å}$, $b = 3.92\,\text{Å}$, $c = 6.74\,\text{Å}$, and
monoclinic angle $\beta = {105.03}^{\circ}$ \[6, 10, 11\]. A Materials
Project entry for conventional cell relaxation yields lattice parameters
$a = 3.9168\,\text{Å}$, $b = 7.0416\,\text{Å}$, $c = 6.7421\,\text{Å}$
with
$(\alpha,\beta,\gamma) = ({104.42}^{\circ},{90.00}^{\circ},{106.15}^{\circ})$.
We use these relaxed crystallographic parameters only as a structural
cross-check; the optical constants are anchored to bulk optical
measurements and thin-film ellipsometry. In monoclinic systems, the
twofold symmetry axis is parallel to the crystallographic $b$ axis,
which is symmetry-constrained to be a principal dielectric axis, denoted
here as $y'$. The other two principal dielectric axes, $x'$ and $z'$,
lie within the $ac$ crystallographic plane and are tilted by an
extinction angle $\theta_{ext}(\lambda)$ relative to the
crystallographic $a$ and $c^{*}$ directions.

We define a Cartesian reference frame $(x_{C},y_{C},z_{C})$ aligned with
the crystal layer: $x_{C} \parallel a$, $y_{C} \parallel b$, and
$z_{C} \parallel \mathbf{c}^{*}$, where the reciprocal lattice vector
$\mathbf{c}^{*}$ represents the normal to the cleavage $(001)$ plane. In
this Cartesian representation, the crystallographic $c$ axis lies in the
$x_{C}z_{C}$ plane and is tilted by
$\beta - 90^{\circ} = {15.03}^{\circ}$ relative to the layer normal
$z_{C}$:

$$\begin{pmatrix}
a \\
b \\
c
\end{pmatrix} = \begin{pmatrix}
a_{0} & 0 & 0 \\
0 & b_{0} & 0 \\
c_{0}\cos\beta & 0 & c_{0}\sin\beta
\end{pmatrix}\begin{pmatrix}
{\widehat{x}}_{C} \\
{\widehat{y}}_{C} \\
{\widehat{z}}_{C}
\end{pmatrix},\mspace{9mu}\mspace{9mu}$$

where $a_{0},b_{0},c_{0}$ are the lattice constants. The principal
dielectric frame $(x',y',z')$ is related to the crystal frame
$(x_{C},y_{C},z_{C})$ by a rotation of the extinction angle
$\theta_{ext}$ about the $y_{C}$ twofold axis:

$$\begin{pmatrix}
x' \\
y' \\
z'
\end{pmatrix} = \begin{pmatrix}
\cos\theta_{ext} & 0 & - sin\theta_{ext} \\
0 & 1 & 0 \\
\sin\theta_{ext} & 0 & \cos\theta_{ext}
\end{pmatrix}\begin{pmatrix}
x_{C} \\
y_{C} \\
z_{C}
\end{pmatrix}.$$

Because NbOCl~2~ is a layered van der Waals crystal with exceptionally
weak interlayer coupling, its principal dielectric axes are almost
perfectly locked to the layer normal $\mathbf{c}^{*}$ and in-plane
cleavage axis $a$. Polarimetry measurements and density-functional
theory (DFT) calculations confirm that the in-plane monoclinic
dispersion is extremely weak, with a near-zero extinction angle
($\theta_{ext}(\lambda) < {1.5}^{\circ}$) across the entire 775-1550 nm
wavelength window \[6, 8, 14\]. Setting $\theta_{ext} \approx 0^{\circ}$
is thus a robust bulk-crystal approximation, yielding
$x' \approx x_{C} \parallel a$, $y' \approx y_{C} \parallel b$, and
$z' \approx z_{C} \parallel \mathbf{c}^{*}$.

## **Rotated Tensor Formulation and Off-Diagonal Permittivity**

In the principal dielectric frame $(x',y',z')$, the relative
permittivity tensor is diagonal:

$$\begin{array}{r}
\mathbf{\varepsilon}_{r,cry}(\omega) = \begin{pmatrix}
\varepsilon_{x}(\omega) & 0 & 0 \\
0 & \varepsilon_{y}(\omega) & 0 \\
0 & 0 & \varepsilon_{z}(\omega)
\end{pmatrix},\mspace{9mu}\mspace{9mu} \\
\varepsilon_{j}(\omega) = \lbrack n_{j}(\omega) + i\kappa_{j}(\omega)\rbrack^{2},\mspace{9mu}\mspace{9mu}
\end{array}$$

where the complex principal indices $n_{j} + i\kappa_{j}$ encode both
the dispersive refractive index and material absorption. Biaxial
anisotropy is strong ($n_{x} \neq n_{y} \neq n_{z}$, with
$|n_{x} - n_{y}| \approx 0.124$ at 775 nm), requiring a full-vectorial
electromagnetic model \[9, 12, 14\].

The waveguide core is formed by transfer of an exfoliated flake, which
is rotated by an angle $\theta_{ti}$ about the out-of-plane
$\widehat{z}$ direction relative to the propagation axis. Using a
Cleavage rotation operator:

$$\mathbf{R}_{z}(\theta) = \begin{pmatrix}
\cos\theta & - sin\theta & 0 \\
\sin\theta & \cos\theta & 0 \\
0 & 0 & 1
\end{pmatrix},\mspace{9mu}\mspace{9mu}$$

the permittivity tensor in the waveguide coordinate frame $(x,y,z)$ is
given by:

$$\mathbf{\varepsilon}_{r}(\omega;\theta_{ti}) = \mathbf{R}_{z}(\theta_{ti})\,\mathbf{\varepsilon}_{r,cry}(\omega)\,\mathbf{R}_{z}^{T}(\theta_{ti}),\mspace{9mu}\mspace{9mu}$$

which yields the following components:

$$\begin{array}{r}
\varepsilon_{xx} = \varepsilon_{x}\cos^{2}\theta + \varepsilon_{y}\sin^{2}\theta,\mspace{9mu}\mspace{9mu} \\
\varepsilon_{yy} = \varepsilon_{x}\sin^{2}\theta + \varepsilon_{y}\cos^{2}\theta,\mspace{9mu}\mspace{9mu} \\
\varepsilon_{xy} = \varepsilon_{yx} = (\varepsilon_{x} - \varepsilon_{y})sin\theta\cos\theta,\mspace{9mu}\mspace{9mu} \\
\varepsilon_{zz} = \varepsilon_{z},\mspace{9mu}\mspace{9mu}
\end{array}$$

where $\theta \equiv \theta_{ti}$. The off-diagonal term
$\varepsilon_{xy}$ couples the transverse polarizations and is maximized
at $\theta_{ti} = 45^{\circ}$.

## **Sellmeier Dispersion Modeling and Biaxial Anisotropy**

In the principal dielectric frame, the dispersion of the relative
permittivity along each principal axis is modeled by a single-pole
Sellmeier relation:

$$\varepsilon_{j}(\lambda) = n_{j}^{2}(\lambda) = A_{j} + \frac{B_{j}\lambda^{2}}{\lambda^{2} - C_{j}},\mspace{9mu}\mspace{9mu}$$

where $A_{j}$ represents the high-frequency dielectric offset, $B_{j}$
is the oscillator strength, $C_{j}$ is the resonance wavelength squared
(in $\text{μ}\text{m}^{2}$), and the wavelength $\lambda$ is in
micrometres. The fitted coefficients for monoclinic NbOCl~2~ are:

$$\begin{array}{r}
A_{x} = 4.52,\mspace{9mu}\mspace{9mu} B_{x} = 2.10,\mspace{9mu}\mspace{9mu} C_{x} = 0.088\,\text{μ}\text{m}^{2},\mspace{9mu}\mspace{9mu} \\
A_{y} = 4.20,\mspace{9mu}\mspace{9mu} B_{y} = 1.85,\mspace{9mu}\mspace{9mu} C_{y} = 0.082\,\text{μ}\text{m}^{2},\mspace{9mu}\mspace{9mu} \\
A_{z} = 4.35,\mspace{9mu}\mspace{9mu} B_{z} = 1.98,\mspace{9mu}\mspace{9mu} C_{z} = 0.085\,\text{μ}\text{m}^{2}.
\end{array}$$

These values are fits to bulk dispersion curves \[6, 13\] (with
residuals $\Delta n < 10^{- 3}$) and should be re-fit when thin-film
ellipsometry data becomes available. Birefringence is high, with
$|n_{x} - n_{y}| \approx 0.124$ at 775 nm.

## **Phase Matching and Characteristic Length Scales**

The modal phase mismatch for SPDC
($\omega_{p} = \omega_{s} + \omega_{i}$) is defined as:

$$\Delta\beta(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i}) = \beta_{p}(\omega_{s} + \omega_{i}) - \beta_{s}(\omega_{s}) - \beta_{i}(\omega_{i}),\mspace{9mu}\mspace{9mu}$$

where $\beta_{j}(\omega) = n_{ef,j}(\omega)\,\omega/c$. At degeneracy
($\omega_{s} = \omega_{i} = \omega_{p}/2$) the crossing condition
simplifies to:

$$n_{ef,HO}(\omega_{p}) = n_{ef,00}(\frac{\omega_{p}}{2}),\mspace{9mu}\mspace{9mu}$$

where HO denotes the higher-order pump mode (${TE}_{10}$) and 00 denotes
the fundamental mode (${TE}_{00}$). Taylor expansion yields:

$$\Delta\beta(\delta\omega) \approx \Delta\beta_{0} + (\beta_{1,p} - \beta_{1,s})\,\delta\omega + \frac{1}{2}\,\beta_{2,ef}\,\delta\omega^{2},\mspace{9mu}\mspace{9mu}$$

where $\beta_{1,j} = \partial\beta_{j}/\partial\omega$ are inverse group
velocities, $\text{GVM} \equiv \beta_{1,p} - \beta_{1,s}$ is the
group-velocity mismatch, and $\beta_{2,ef}$ is the effective group
velocity dispersion. Four characteristic interaction lengths govern the
device physics:

$$\begin{array}{r}
L_{PM} = \frac{\pi}{|\Delta\beta_{0}|},\mspace{9mu}\mspace{9mu} L_{GVM} = \frac{1}{|GVM|\,\Delta\omega_{p}},\mspace{9mu}\mspace{9mu} \\
L_{GVD} = \sqrt{\frac{2}{|\beta_{2,ef}|\,\Delta\omega_{p}^{2}}},\mspace{9mu}\mspace{9mu} L_{los} = \frac{1}{\alpha_{mod}},\mspace{9mu}\mspace{9mu}
\end{array}$$

where $\Delta\omega_{p}$ is the pump bandwidth and the modal attenuation
coefficient is:

$$\alpha_{mod} = \frac{k_{0}}{Re(\beta)}\,\frac{\iint Im(\mathbf{\varepsilon}_{r})\,|\mathbf{E}|^{2}\, dA}{\frac{1}{2}\iint Re(\mathbf{E} \times \mathbf{H}^{*}) \cdot \widehat{z}\, dA}.$$

## **Vectorial Helmholtz Mode Formulations**

For a guided mode propagating as
$\mathbf{E}_{0}(x,y)\, e^{i\beta z - i\omega t}$, the source-free curl
equations yield the coupled transverse Helmholtz system:

$$\frac{\partial^{2}E_{y}}{\partial x\partial y} - \frac{\partial^{2}E_{x}}{\partial y^{2}} + i\beta\frac{\partial E_{z}}{\partial x} + \beta^{2}E_{x} - k_{0}^{2}(\varepsilon_{xx}E_{x} + \varepsilon_{xy}E_{y}) = 0,\mspace{9mu}\mspace{9mu}$$

$$\frac{\partial^{2}E_{x}}{\partial x\partial y} - \frac{\partial^{2}E_{y}}{\partial x^{2}} + i\beta\frac{\partial E_{z}}{\partial y} + \beta^{2}E_{y} - k_{0}^{2}(\varepsilon_{yx}E_{x} + \varepsilon_{yy}E_{y}) = 0,\mspace{9mu}\mspace{9mu}$$

$$- \frac{\partial^{2}E_{z}}{\partial x^{2}} - \frac{\partial^{2}E_{z}}{\partial y^{2}} + i\beta\left( \frac{\partial E_{x}}{\partial x} + \frac{\partial E_{y}}{\partial y} \right) - k_{0}^{2}\varepsilon_{zz}E_{z} = 0,\mspace{9mu}\mspace{9mu}$$

where $k_{0} = \omega/c$. The off-diagonal relative permittivity
component $\varepsilon_{xy}$ couples the $x$- and $y$-polarized fields,
which invalidates scalar or semi-vectorial approximations.

## **Classical and Quantum Coupled-Wave Propagation**

Along with the propagation coordinate $z$, the envelopes $A_{j}(z)$
evolve according to:

$$\begin{array}{r}
\frac{dA_{p}}{dz} = - \frac{\alpha_{p}}{2}A_{p} + i\kappa_{p}\, A_{s}A_{i}\, e^{i\Delta\beta z},\mspace{9mu}\mspace{9mu} \\
\frac{dA_{s}}{dz} = - \frac{\alpha_{s}}{2}A_{s} + i\kappa_{s}\, A_{p}A_{i}^{*}\, e^{- i\Delta\beta z},\mspace{9mu}\mspace{9mu} \\
\frac{dA_{i}}{dz} = - \frac{\alpha_{i}}{2}A_{i} + i\kappa_{i}\, A_{p}A_{s}^{*}\, e^{- i\Delta\beta z},\mspace{9mu}\mspace{9mu}
\end{array}$$

where the mode-coupling coefficients are:

$$\kappa_{j} = \frac{\omega_{j}\varepsilon_{0}\, d_{22}}{4}\,\left| \iint{\widetilde{E}}_{p,y}^{*}{\widetilde{E}}_{s,y}{\widetilde{E}}_{i,y}\, dA \right|,\mspace{9mu}\mspace{9mu}$$

with Poynting-normalized fields ${\widetilde{\mathbf{E}}}_{j}(x,y)$ such
that
$N_{j} = \frac{n_{eff,j}}{2Z_{0}}\iint|\mathbf{E}_{j,t}|^{2}\, dA = 1$.
The spatial overlap integral $\Gamma$ (in $m^{- 2}$) is:

$$\Gamma = \frac{\left| \iint_{\text{Core}}^{}(E_{\text{FH},\text{eff}}^{*})^{2}E_{\text{SH},\text{eff}}\, dxdy \right|^{2}}{\left( \iint_{\text{all}}^{}|\mathbf{E}_{\text{FH}}|^{2}\, dxdy \right)^{2}\iint_{\text{all}}^{}|\mathbf{E}_{\text{SH}}|^{2}\, dxdy},\mspace{9mu}\mspace{9mu}$$

where $E_{j,\text{eff}} = ( - E_{j,x} + E_{j,y})/\sqrt{2}$ for
$\theta_{\text{ti}} = 45^{\circ}$.

For a phase-matched waveguide, the normalized Type-I second-harmonic
generation (SHG) conversion efficiency is:

$$\frac{P_{\text{SH}}}{P_{\text{FH}}^{2}L^{2}} = \frac{8\pi^{2}}{\epsilon_{0}cn_{\text{eff}}^{3}\lambda^{2}}d_{\text{eff}}^{2}\Gamma{sinc}^{2}\left( \frac{\Delta\beta L}{2} \right),\mspace{9mu}\mspace{9mu}$$

where $d_{\text{eff}} = d_{22}/\sqrt{2}$. In a normal (unmatched)
waveguide, the large phase mismatch ($\Delta\beta > 10^{5}\, rad/m$)
clamps the generated second-harmonic power to a negligible value,
whereas modal phase matching ($\Delta\beta = 0$) allows quadratic growth
proportional to $L^{2}$.

The quantum coupled-wave equations (qCWE) govern the spatial evolution
of the mean photon numbers $\langle{\widehat{n}}_{s}\rangle$,
$\langle{\widehat{n}}_{i}\rangle$ and the complex two-photon correlation
moment
$M = M_{R} + iM_{I} = \langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle$:

$$\begin{array}{r}
\frac{d\langle{\widehat{n}}_{s}\rangle}{dz} = - \alpha_{s}\langle{\widehat{n}}_{s}\rangle + 2\kappa_{s}\left( M_{I}cos\Delta\beta z - M_{R}sin\Delta\beta z \right),\mspace{9mu}\mspace{9mu} \\
\frac{d\langle{\widehat{n}}_{i}\rangle}{dz} = - \alpha_{i}\langle{\widehat{n}}_{i}\rangle + 2\kappa_{i}\left( M_{I}cos\Delta\beta z - M_{R}sin\Delta\beta z \right),\mspace{9mu}\mspace{9mu} \\
\frac{dM_{R}}{dz} = - \frac{\alpha_{s} + \alpha_{i}}{2}M_{R} - \kappa_{p}sin\Delta\beta z\,\left( \langle{\widehat{n}}_{s}\rangle + \langle{\widehat{n}}_{i}\rangle + 1 \right),\mspace{9mu}\mspace{9mu} \\
\frac{dM_{I}}{dz} = - \frac{\alpha_{s} + \alpha_{i}}{2}M_{I} + \kappa_{p}cos\Delta\beta z\,\left( \langle{\widehat{n}}_{s}\rangle + \langle{\widehat{n}}_{i}\rangle + 1 \right).
\end{array}$$

The $+ 1$ vacuum term in the correlation equations acts as the vacuum
noise seed that drives spontaneous parametric generation from a pure
vacuum state.

The joint spectral state is characterized by the Joint Spectral
Amplitude (JSA) $f(\omega_{s},\omega_{i})$ and Schmidt decomposition:

$$\begin{array}{r}
f(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i}) = \alpha(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i})\Phi(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i}),\mspace{9mu}\mspace{9mu} \\
\Phi(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i}) = \int_{0}^{L}e^{- \bar{\alpha}(z)/2}e^{i\Delta\beta(\omega_{s},\omega_{i})z}\, dz,\mspace{9mu}\mspace{9mu} \\
f(\omega_{s},\mspace{9mu}\mspace{9mu}\omega_{i}) = \sum_{k}^{}\sqrt{\lambda_{k}}\phi_{k}(\omega_{s})\psi_{k}(\omega_{i}),\mspace{9mu}\mspace{9mu}
\end{array}$$

where
$\bar{\alpha}(z) = \alpha_{p}z + (\alpha_{s} + \alpha_{i})(L - z)$, and
$\lambda_{k}$ are the normalized Schmidt eigenvalues
($\sum_{k}^{}\lambda_{k} = 1$). The joint spectral purity $P$ is:

$$P = \sum_{k}^{}\lambda_{k}^{2} = \frac{1}{K},\mspace{9mu}\mspace{9mu}$$

where $K$ is the Schmidt number.

To model the quantum emission characteristics under realistic detector
constraints, we define the absolute pair generation rate (PGR) and
coincidence-to-accidental ratio (CAR). The physical nonlinear coupling
overlap $\Theta$ in units of $m^{- 1}$ is given by:

$$\Theta = \frac{\Gamma}{\sqrt{A_{core}}},\mspace{9mu}\mspace{9mu}$$

where $\Gamma$ is the dimensionless overlap integral (Eq. 19) and
$A_{core} = dxdy$ is the spatial grid cell area. The absolute spectral
pair generation rate density $\eta_{pair}$ (in pairs/s/W/Hz) is:

$$\eta_{pair} = \frac{\mu_{0}\omega_{s}^{2}d_{22}^{2}\Theta^{2}}{4c \cdot n_{\text{eff},p}n_{\text{eff},s}n_{\text{eff},i}} \times \left| \int_{0}^{L}e^{- \bar{\alpha}(z)/2}e^{i\Delta\beta z}\, dz \right|^{2}.$$

Integrating over the collection bandwidth $B$ (set to $5000\, GHz$) and
scaling by the average pump power $P_{pump}$, the total generated PGR
(in cps) is:

$$PGR = \eta_{pair} \cdot P_{pump} \cdot B.$$

The mean photon pair number per pulse is $\mu = PGR/f_{rep}$, where
$f_{rep} = 80\, MHz$ is the laser repetition rate. Under a limited
physical model for detector noise, we incorporate channel efficiencies
$\eta_{s} = \eta_{i} = 0.1$ and a dark count probability per pulse
$p_{dark} = 1.2 \times 10^{- 4}$. The coincidence probability $N_{c}$
and accidental coincidence probability $N_{a}$ per pulse are:

$$\begin{array}{r}
N_{c} = \mu\eta_{s}\eta_{i},\mspace{9mu}\mspace{9mu} \\
N_{a} = (\mu\eta_{s} + p_{dark})(\mu\eta_{i} + p_{dark}).
\end{array}$$

The coincidence-to-accidental ratio is then given by:

$$CAR = \frac{N_{c}}{N_{a}}.$$

The heralded second-order correlation $g_{H}^{(2)}(0)$ under these noise
contributions is evaluated as a weighted average of the ideal heralded
single-photon state and the noise-dominated background triggers:

$$g_{H}^{(2)}(0) = P_{true} \cdot (1 + P)\mu + P_{noise} \cdot 1.0,\mspace{9mu}\mspace{9mu}$$

where $P$ is the JSA spectral purity, and the probabilities of true and
noise-triggered herald events are:

$$\begin{array}{r}
P_{true} = \frac{\mu\eta_{i}}{\mu\eta_{i} + p_{dark}},\mspace{9mu}\mspace{9mu} \\
P_{noise} = \frac{p_{dark}}{\mu\eta_{i} + p_{dark}}.
\end{array}$$

Under propagation loss, the survival probability is
$\eta_{c} = e^{- \alpha_{mod}L}$, and the facet heralding efficiency is:

$$\eta_{h} = e^{- \alpha_{i}L} \cdot P.$$

These performance formulations provide the mathematical foundation for
evaluating the quality of the biphoton states predicted by the neural
surrogate model.

# **Physics-Informed Deep Learning Methodology**

## **Audited FDE Dataset**

The training database is generated with a full-vectorial
finite-difference eigenmode (FDE) solver at the pump wavelength
$\lambda_{p} = 775\, nm$ and the degenerate signal/idler wavelength
$\lambda_{s,i} = 1550\, nm$ \[16, 17\]. The raw sweep spans
$w,h \in \lbrack 100,1000\rbrack\, nm$ on a $10 \times 10$ grid; after
target-mode auditing, the retained paired data occupy
$w,h \in \lbrack 200,1000\rbrack\, nm$. For each geometry, the solver
attempts the first six modes at both wavelengths and exports complex
effective indices, group indices, and six-component vector field
profiles on a uniform $128 \times 128$ grid.

The final supervised set is intentionally strict. We use the 775 nm
mode-5 pump target and the 1550 nm mode-1 signal/idler target only when
both entries are finite, guided, and accompanied by nonzero vector
fields. In the index tables, the 30 rejected geometries comprise 28
cases where both target modes are non-finite and 2 cases where only the
1550 nm signal target is non-finite; no rejected target pair in the
current tables fails solely because of the guided-mask flag. This leaves
70 paired geometries, or 140 single-mode samples for transverse
training. The same pairing is used in Stage 2 so that the nonlinear
coupling $\Gamma$ and phase mismatch are always computed from fields
belonging to one physical cross-section.

Coordinates, dimensions, and wavelengths are normalized before entering
the network:

$$\begin{array}{r}
\widetilde{x} = x/100\, nm,\mspace{9mu}\mspace{9mu}\widetilde{y} = y/100\, nm,\mspace{9mu}\mspace{9mu} \\
\widetilde{w} = w/1000\, nm,\mspace{9mu}\mspace{9mu}\widetilde{h} = h/1000\, nm,\mspace{9mu}\mspace{9mu} \\
\widetilde{\lambda} = \lambda/775\, nm.
\end{array}$$

The spatial coordinate pair $\mathbf{r} = (\widetilde{x},\widetilde{y})$
is lifted by a fixed random Fourier feature embedding,

$$\mathbf{\gamma}(\mathbf{r}) = \frac{1}{\sqrt{D}}\left\lbrack sin(\mathbf{Br}),\mspace{9mu}\mspace{9mu} cos(\mathbf{Br}) \right\rbrack,\mspace{9mu}\mspace{9mu}$$

with $D = 256$ and Gaussian projection bandwidth $\sigma = 10$. This
embedding improves the representation of sharp modal features near
dielectric interfaces.

## **Neural Surrogate Architecture**

![](media/image2.png){width="5.833333333333333in"
height="2.9030839895013125in"}

Figure 2: Master schematic of the NanoPhotoNet-MPM workflow. Waveguide
geometry, coordinate grid, wavelength, mode index, and polarization
labels used as surrogate inputs. Stage 1 transverse operator surrogate,
where branch and trunk networks synthesize six-component modal fields
and predict the corresponding effective index. Deterministic physics
post-processing layer that converts modal outputs and material
parameters into phase-mismatch and coupling inputs for longitudinal
propagation. Stage 2 seeded coupled-wave propagator for the classical
field envelopes Ap(z), As(z), and Ai(z) under specified initial
conditions and propagation losses. This fixed architecture figure
defines the computational workflow; the following master figures audit
the physical validity, loss budget, phase matching, purity limits, and
fabrication sensitivity.

We configure the sequential layers and audit the parameter counts of the
NanoPhotoNet-MPM surrogate modules. Table 3 reports the sequential
configuration and parameter count of the NanoPhotoNet-MPM surrogate
modules. In the surrogate, $\Gamma$ denotes the dimensionless nonlinear
modal overlap integral computed from the transverse field profiles
(Eq. 19), while $\kappa_{j}$ (implemented as $K_{j}$ in Eq. 18) is the
mode-coupling coefficient that enters the coupled-wave equations.

+-------------------+---------------------------+-------------------+-----------------+-----------------+
| **Layer type**    | **Configuration /         | **Input shape**   | **Output        | **Parameters**  |
|                   | Activations**             |                   | shape**         |                 |
+===================+===========================+===================+=================+=================+
| *Stage 1 --- EigenmodeDeepONet (Transverse Supervised Solver)*                                        |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Branch input MLP  | 3×\[Linear+LN+GELU\]      | (B, 5)            | (B, 256)        | 134,656         |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Branch projection | Linear, outputs 6P        | (B, 256)          | (B, 768)        | 197,376         |
|                   | synthesis coefficients    |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Branch index head | Linear+LN+GELU+Linear     | (B, 256)          | (B, 1)          | 16,641          |
|                   | n~eff~                    |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Trunk input RFF   | Frozen RFF, σ=10, D=512   | (B, 2)            | (B, 512)        | 0               |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Trunk MLP         | 3×\[Linear+LN+GELU\]      | (B, 512)          | (B, 128)        | 593,280         |
|                   | basis v(r)                |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Branch-Trunk      | Dot-product E~q~=u~q~v    | (B, 768) × (B,    | (B, 6)          | 0               |
| synthesis         |                           | 128)              |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| *Physics Post-Processing (Deterministic Interface)*                                                   |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Physics           | Analytic overlap Γ,       | fields, n~eff~    | Γ, Δβ           | 0               |
| post-proc.        | mismatch Δβ               |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| *Stage 2 --- Combined qCWE-PINN (Longitudinal Propagator, Classical + Quantum heads)*                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| State input       | (Γ, Δβ, α~p~, α~s~, α~i~, | (B, 9)            | (B, 15)         | 0               |
|                   | A^0^~p~, A^0^~s~,         |                   |                 |                 |
|                   | A^0^~i~, z) + sin/cos     |                   |                 |                 |
|                   | encodings                 |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Shared trunk      | LinearSiLU +              | (B, 15)           | (B, 256)        | 398,848         |
|                   | 3×ResBlock\[SiLU\]        |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Classical CWE     | Linear+SiLU+Linear +      | (B, 256)          | (B, 6)          | 67,334          |
| head              | analytic-IC gate          |                   |                 |                 |
|                   | (predicts A~p~, A~s~,     |                   |                 |                 |
|                   | A~i~)                     |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Quantum qCWE head | Linear+SiLU+Linear + κ^2^ | (B, 256)          | (B, 4)          | 66,820          |
|                   | z^2^ scaling (predicts    |                   |                 |                 |
|                   | n~s~, n~i~, Re M, Im M)   |                   |                 |                 |
+-------------------+---------------------------+-------------------+-----------------+-----------------+
| Total trainable parameters                                        | 1,474,955                         |
+-------------------------------------------------------------------+-----------------------------------+

: Table 3: Comparison of optimized SPDC mode configurations and types. W
and H are waveguide width and height in nm. Γ is the nonlinear modal
coupling integral. Modes denote (m~p~, m~s~, m~i~).

![](media/image3.png){width="5.833331146106737in"
height="3.307202537182852in"}

Figure 3: Anisotropic optical response, modal phase-matching landscape,
and neural surrogate training convergence. (a) Principal refractive
indices n~x~, n~y~, n~z~ of monoclinic NbOCl2 alongside Sellmeier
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
classical RK4 reference (L~RK4~), classical CWE residual (L~CWE~),
quantum RK4 reference (L~qRK4~), and quantum qCWE residual (L~qCWE~)
terms.

As illustrated in the schematic framework in Fig. 2, NanoPhotoNet-MPM
contains two main modules. The transverse module is an EigenmodeDeepONet
that maps
$\mathbf{p} = (\widetilde{w},\widetilde{h},\widetilde{\lambda},m_{idx},p_{TE})$
and $\mathbf{r}$ to the six field components and the effective index.
Its branch network produces component-wise synthesis coefficients,

$$\mathbf{u}(\mathbf{p}) \in \mathbb{R}^{6 \times P},\mspace{9mu}\mspace{9mu}\quad\quad P = 128,\mspace{9mu}\mspace{9mu}$$

and its trunk network produces spatial basis functions

$$\mathbf{v}(\mathbf{r}) \in \mathbb{R}^{P}.$$

The field is synthesized by the DeepONet dot product

$${\widehat{E}}_{q}(x,\mspace{9mu}\mspace{9mu} y) = \sum_{k = 1}^{P}u_{q,k}(\mathbf{p})v_{k}(\mathbf{r}),\mspace{9mu}\mspace{9mu}\quad\quad q \in \{ 1,\mspace{9mu}\mspace{9mu}\ldots,\mspace{9mu}\mspace{9mu} 6\}.$$

A parallel index head predicts ${\widehat{n}}_{eff}$ from the branch
features. A deterministic physics post-processing layer then computes
the nonlinear modal overlap integral $\Gamma$ (Eq. 19) and the phase
mismatch $\Delta\beta$ analytically from the predicted fields and
effective indices. These serve as the seeding parameters for the
longitudinal propagator.

The longitudinal module is a Combined qCWE-PINN with two output heads
sharing a single trunk. Its input state encodes
$(\Gamma,\Delta\beta,\alpha_{p},\alpha_{s},\alpha_{i},A_{p}^{0},A_{s}^{0},A_{i}^{0},z)$
augmented with sinusoidal $z$-encodings and phase-matching encodings
$sin(\Delta\beta z)$, $cos(\Delta\beta z)$, which inject explicit phase
information for sharp oscillatory dynamics. The *classical CWE head*
predicts the real and imaginary parts of the field envelopes
$(A_{p},A_{s},A_{i})$; the analytic lossy initial-value solution is used
as a hard gate so that $z = 0$ initial conditions are satisfied by
construction. We emphasize that because the coupled-wave equations are
classical and deterministic, they do not include a quantum vacuum
fluctuation term. Consequently, with zero initial signal/idler seed, the
output fields remain exactly zero. We therefore initialize the solver
with a classical seed amplitude of $10^{- 6}$ and treat the simulated
longitudinal field envelopes as classical propagation estimates rather
than absolute quantum pair-generation rates. The *quantum qCWE head*
predicts the mean photon numbers $\langle{\widehat{n}}_{s}\rangle$,
$\langle{\widehat{n}}_{i}\rangle$ and the complex two-photon correlation
moment
$M = \langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle = M_{R} + iM_{I}$,
with outputs scaled by $\kappa^{2}z^{2}$ and $\kappa z$ respectively to
enforce the correct perturbative growth behaviour at small $z$. The
trunk basis $\mathbf{v}(\mathbf{r})$ is shared across all six output
components, with component differences entering through six separate
branch-coefficient vectors $\mathbf{u}_{q}(\mathbf{p})$. Layer
normalization is used throughout instead of batch normalization because
the retained dataset contains only 70 paired geometries, avoiding
dependence on noisy mini-batch statistics. The larger trunk parameter
count reflects the need to represent sharp transverse spatial basis
functions, while the branch network supplies the geometry-conditioned
synthesis coefficients.

## **Training Objectives**

Stage 1 trains only the transverse solver. The effective-index target is
supervised by the mean squared error over all $N_{data}$ samples:

$$\mathcal{L}_{n_{eff}} = \frac{1}{N_{data}}\sum_{i = 1}^{N_{data}}\left| {\widehat{n}}_{eff}^{(i)} - n_{eff}^{FDE,(i)} \right|^{2}.$$

The field loss $\mathcal{L}_{data}$ combines a weighted pixel-wise mean
squared error with magnitude-based and signed-vector modal overlap
penalties, all averaged over the $N_{data}$ samples:

$$\mathcal{L}_{data} = \mathcal{L}_{n_{eff}} + \mathcal{L}_{wfield} + \mathcal{L}_{mag\, ov} + \mathcal{L}_{vec\, ov},\mspace{9mu}\mspace{9mu}$$

where $\mathcal{L}_{wfield}$, $\mathcal{L}_{mag\, ov}$, and
$\mathcal{L}_{vec\, ov}$ denote the weighted field error, the
magnitude-based overlap, and the signed vectorial overlap metrics,
respectively. Boundary and wave equation constraints are imposed via
penalty terms:

$$\mathcal{L}_{BC} = \frac{1}{N_{data}}\sum_{i = 1}^{N_{data}}{\oint_{\partial\Omega}^{}\left| {\widehat{\mathbf{E}}}^{(i)} \right|^{2}}dl,\mspace{9mu}\mspace{9mu}$$

and the spatial Helmholtz residual is evaluated over the grid
collocation points:

$$\mathcal{L}_{Helm} = \frac{1}{N_{data}}\sum_{i = 1}^{N_{data}}\frac{1}{N_{r}}\sum_{j = 1}^{N_{r}}\left| \nabla \times \nabla \times {\widehat{\mathbf{E}}}^{(i)}(\mathbf{r}_{j}) \right.\ \left. \  - k_{0}^{2}\mathbf{\varepsilon}^{(i)}(\mathbf{r}_{j}){\widehat{\mathbf{E}}}^{(i)}(\mathbf{r}_{j}) \right|^{2}.$$

The total Stage 1 objective function combines these terms with fixed
hyperparameters:

$$\mathcal{L}_{Stage\, 1} = \lambda_{n}\mathcal{L}_{n_{eff}} + \lambda_{wf}\mathcal{L}_{wfield} + \lambda_{mag}\mathcal{L}_{mag,ov} + \lambda_{vec}\mathcal{L}_{vec,ov} + \lambda_{BC}\mathcal{L}_{BC} + \lambda_{Helm}\mathcal{L}_{Helm}.$$

Stage 2 freezes the transverse solver and trains the propagator on
paired pump-signal geometries. The physics residual losses are evaluated
against the CWE and qCWE systems already stated in Section 2 (Eqs. 15-17
and 21-24). The CWE residual loss is:

$$\mathcal{L}_{CWE} = \frac{1}{N_{z}}\sum_{k = 1}^{N_{z}}\left( |\mathcal{R}_{p}(z_{k})|^{2} + |\mathcal{R}_{s}(z_{k})|^{2} + |\mathcal{R}_{i}(z_{k})|^{2} \right),\mspace{9mu}\mspace{9mu}$$

where the residuals $\mathcal{R}_{j}(z)$ are defined by moving the
right-hand side of Eqs. 15-17 to the left-hand side. The boundary
condition is monitored by the initial condition loss:

$$\mathcal{L}_{IC} = \sum_{j \in \{ p,s,i\}}^{}\left| {\widehat{A}}_{j}(0) - A_{j}^{0} \right|^{2}.$$

The quantum qCWE residual loss is defined in the same flow:

$$\mathcal{L}_{qCWE} = \frac{1}{N_{z}}\sum_{k = 1}^{N_{z}}(|\mathcal{R}_{n_{s}}(z_{k})|^{2} + |\mathcal{R}_{n_{i}}(z_{k})|^{2} + |\mathcal{R}_{M_{R}}(z_{k})|^{2} + |\mathcal{R}_{M_{I}}(z_{k})|^{2}),\mspace{9mu}\mspace{9mu}$$

where each residual $\mathcal{R}_{\bullet}(z_{k})$ is computed from the
mismatch in Eqs. 21-24. The classical propagator head is supervised by
the classical RK4 reference solution $\mathcal{L}_{RK4}$, while the
quantum propagator head is supervised by the quantum RK4 reference
solution $\mathcal{L}_{qRK4}$.

The total Stage 2 training loss is:

$$\mathcal{L}_{Stage\, 2} = \lambda_{CWE}\mathcal{L}_{CWE} + \lambda_{IC}\mathcal{L}_{IC} + \lambda_{RK4}\mathcal{L}_{RK4} + \lambda_{qRK4}\mathcal{L}_{qRK4} + \lambda_{qCWE}\mathcal{L}_{qCWE},\mspace{9mu}\mspace{9mu}$$

with initialization defaults $\lambda_{CWE} = 0.2$, $\lambda_{IC} = 10$,
$\lambda_{RK4} = 1$, $\lambda_{qRK4} = 1$, and $\lambda_{qCWE} = 0.1$.
All weights are dynamically adjusted during training by Neural Tangent
Kernel (NTK)-based gradient balancing, which rescales each component
proportionally to $Tr(\mathbf{K}_{ref})/Tr(\mathbf{K}_{j})$ so that no
single loss term dominates the optimisation landscape. Because
$\mathcal{L}_{RK4}$ is also the dominant Stage 2 training target, it is
not treated as independent validation of the propagator. It verifies
consistency with the reference ODE integrator over the sampled
$(\Gamma,\Delta\beta,\alpha)$ range. Out-of-distribution propagation
tests remain required before using the neural propagator as a
stand-alone replacement for RK4.

We conducted a full data-only ablation study by retraining the
transverse solver with $\lambda_{Helm} = 0$ and comparing it to the
physics-informed model ($\lambda_{Helm} = 0.01$). This ablation study
(detailed in Section 4) confirms that the physics regularizer is
necessary to enforce boundary conditions and suppress unphysical spatial
oscillations in the field reconstructions, without compromising
index-prediction accuracy. Below 0.003 the Helmholtz residual
contributes negligible gradients to the optimizer and the learned field
profiles develop unphysical oscillations at the waveguide boundary;
above 0.03 the physics term dominates early-epoch updates and delays
index convergence by approximately 20% more epochs. The remaining
Stage 1 weights ($\lambda_{n} = 100$, $\lambda_{wf} = 20$, etc.) were
calibrated by loss-magnitude matching at initialization so that each
component contributes a comparable gradient norm at the start of
training. Thus, the physics residual term acts as a crucial spatial
regularizer that guides the optimization toward physically valid
solutions.

The stability of the training process is monitored via the learning
curves of both stages of the surrogate framework. As shown in
Fig. 3(e),(f), the transverse solver (Stage 1) and the longitudinal
propagator (Stage 2) exhibit stable validation error convergence. The
index and profile losses decrease smoothly, demonstrating that the
network successfully minimizes supervised errors alongside physical
boundary and Helmholtz terms. A detailed sensitivity analysis of
boundary errors with respect to waveguide dimensions confirms the
stability of this approach.

## **Post-Training Geometry Optimization**

After training, the surrogate is embedded in a genetic optimizer to
search for optimal waveguide cross-sections. For a fixed mode
combination and propagation length $L = 5.0\, mm$, the continuous
genetic algorithm (GA) search over waveguide dimensions $(w,h)$ is
executed by minimizing a scalar fitness cost function:

$$\begin{array}{r}
\min_{w,\mspace{9mu}\mspace{9mu} h}\quad\mathcal{F}_{op}(w,\mspace{9mu}\mspace{9mu} h) \\
\text{s.t.}\quad w \in \lbrack 100.0,\mspace{9mu}\mspace{9mu} 1000.0\rbrack\, nm,\mspace{9mu}\mspace{9mu} \\
h \in \lbrack 100.0,\mspace{9mu}\mspace{9mu} 1000.0\rbrack\, nm,\mspace{9mu}\mspace{9mu}
\end{array}$$

where the scalar fitness cost is defined log-arrhythmically to balance
the scale mismatch between phase matching and quantum correlation
metrics:

$$\mathcal{F}_{op}(w,\mspace{9mu}\mspace{9mu} h) = \frac{|\Delta\beta(w,\mspace{9mu}\mspace{9mu} h)|}{200} - 0.6\log_{10}\eta_{h} - 0.4\log_{10}\frac{CAR}{10^{5}},\mspace{9mu}\mspace{9mu}$$

where the heralding efficiency $\eta_{h}$ and coincidence-to-accidental
ratio (CAR) are predicted by the quantum CombinedPINN propagator at
$L = 5\, mm$ under classical seed propagation conditions. Minimizing
$\mathcal{F}_{op}$ simultaneously drives the phase mismatch to zero
while maximizing the heralding efficiency and CAR. This optimizer is
used as an exploratory controller, while all phase-matching and JSA
claims are re-evaluated from the trained physical model. The weights in
Eq. (54) have not been exhaustively ablated; therefore, the optimizer
output is reported as a model-derived phase-matching hypothesis, not as
a certified global optimum. The continuous genetic algorithm (GA)
configuration employs a population size of 30 candidates evolving over
20 generations within the search domain
$w,h \in \lbrack 100,1000\rbrack\, nm$ (clipped to bounds after
mutation). We use elitism to retain the top 15% of candidates (minimum
of 2) in each generation, three-candidate tournament parent selection
based on sorted fitness ranks, arithmetic crossover interpolation
between selected parents, and a mutation probability of 0.20 using
Gaussian perturbation with standard deviation
$\sigma_{w} = \sigma_{h} = 35\, nm$.

# **Computational Results and Framework Verification**

The results are reported with a strict separation between data
supervision and design inference. The FDE database is used to train and
benchmark the transverse neural eigensolver; the phase-matched geometry,
tolerance curves, length response, and JSA quantities are then evaluated
from the trained neural framework. The FDE database configurations and
audited training statistics are detailed in Section 3. This separate
dataset audit prevents the paper-level design claim from being a direct
lookup of the FDE table.

## **Model-Derived Phase Matching**

The trained model predicts a degenerate modal phase-matching point at

$$\begin{array}{r}
w_{\Delta\beta = 0} = 283.21\, nm,\mspace{9mu}\mspace{9mu} \\
h_{\Delta\beta = 0} = 500.00\, nm,\mspace{9mu}\mspace{9mu}
\end{array}$$

where the phase mismatch is $|\Delta\beta| = 1.0\, rad/m$ and the modal
coupling is $\Gamma = 0.035$. This phase-matched geometry serves as our
degenerate design hypothesis.

The predicted degenerate phase-matching point
($w = 283.21\, nm,h = 500.00\, nm$) lies inside our audited grid bounds
($w,h \in \lbrack 200,1000\rbrack\, nm$). This geometry is well-guided
and free of substrate leakage. However, the continuous zero should be
treated as a model-derived design hypothesis that requires off-grid FDE
solve validation before manufacturing. The current index audit gives a
95th-percentile absolute effective-index error of $9.57 \times 10^{- 3}$
and a maximum error of $3.03 \times 10^{- 2}$ across the paired targets.
At degeneracy the pump and signal terms enter the phase mismatch
$\Delta\beta$ with equal coefficients, so a worst-sign 95th-percentile
differential index error corresponds to a phase-mismatch uncertainty of
order $1.55 \times 10^{5}\, rad/m$. This is larger than the residual
mismatch at the model crossing and reinforces that an off-grid FDE
calculation is required before the crossing is certified.

The model-predicted effective-index crossing at the design height
($h = 500\, nm$) is shown in Fig. 3(b). Because this high-index-contrast
scheme relies on coupling spatial modes of different orders, the
alignment of propagation constants is exceptionally sensitive to
waveguide cross-section. For a 5 mm device, the width tolerance FWHM is
only $0.080\, nm$. Comprehensive sweeps of these tolerance
characteristics, including interaction length scaling, are calculated to
define these bounds. The local retuning slopes can be evaluated from the
model response, and pump wavelength tuning can correct small dimensional
offsets. Wavelength tuning thus provides a practical tuning knob to
restore phase matching after sub-nanometer dimensional variations.

## **Modal Field Reconstruction Verification**

To verify that the neural surrogate model (EigenmodeDeepONet) correctly
learns the physical shape of the waveguide modes rather than merely
interpolating the effective indices, we evaluate its predicted
transverse field profiles against the FDE ground truth. Figure 4
compares the predicted and FDE-calculated normalized electric field
magnitudes ($|E|$) at the model-derived optimal design point
($w^{*} = 283.21\, nm,h^{*} = 500.00\, nm$).

As shown in Fig. 4, the predicted field profiles are in excellent
agreement with the FDE reference solver. The transverse shape, modal
confinement, and field decay into the air cladding and SiO$_{2}$
substrate are reconstructed with high fidelity. The peak absolute local
reconstruction error remains below 0.05 across the coordinate grid, and
the modal field overlap reaches 0.916 for the pump mode
($\text{TE}_{10}$) and 0.969 for the fundamental signal mode
($\text{TE}_{00}$). This close agreement demonstrates that the trunk
network's learned basis functions and the branch network's geometric
projection are physically regularized, capturing the sharp field
discontinuities at the NbOCl$_{2}$ dielectric interface without
introducing numerical instabilities or Gibbs oscillations. The complete
model validation metrics are summarized in Table 4.

+------------------------------+------------------------+------------------------+
| **A. Neural Surrogate Validation Metrics**                                     |
+------------------------------+-------------------------------------------------+
| Metric                       | Value                                           |
+------------------------------+-------------------------------------------------+
| Index MAE (10-fold residual  | (4.16 ± 0.75)×10^-3^                            |
| resampling, 140 paired       |                                                 |
| targets)                     |                                                 |
+------------------------------+-------------------------------------------------+
| Index 95th-pctl. error       | 9.57×10^-3^                                     |
+------------------------------+-------------------------------------------------+
| Pump-field overlap at design | 0.916                                           |
| point (w\^\*, h\^\*)         |                                                 |
+------------------------------+-------------------------------------------------+
| Signal-field overlap at      | 0.969                                           |
| design point (w\^\*, h\^\*)  |                                                 |
+------------------------------+-------------------------------------------------+
| Stage 1 validation loss      | 1.74                                            |
+------------------------------+-------------------------------------------------+
| Stage 1 field-Gamma loss     | 3.34×10^-1^                                     |
+------------------------------+-------------------------------------------------+
| Stage 2 RK4-reference loss   | 9.37×10^-10^                                    |
+------------------------------+-------------------------------------------------+
| Stage 2 CWE residual loss    | 8.30×10^-8^                                     |
+------------------------------+-------------------------------------------------+
| Model-derived phase-matched  | 283.21×500.00 nm                                |
| geometry                     |                                                 |
+------------------------------+-------------------------------------------------+
| Width FWHM (L=5 mm)          | 0.080 nm                                        |
+------------------------------+-------------------------------------------------+
| Pump-λ FWHM at model zero    | N/A                                             |
+------------------------------+-------------------------------------------------+
| Nonlinear coupling Γ at      | 0.035                                           |
| model zero                   |                                                 |
+------------------------------+-------------------------------------------------+
| Normalized coupling metric Γ | 3.5 pm/V                                        |
| d~22~                        |                                                 |
+------------------------------+-------------------------------------------------+
| Pair-rate power-law slope    | 1.00                                            |
+------------------------------+-------------------------------------------------+
| HOM visibility upper bound   | 0.122                                           |
+------------------------------+-------------------------------------------------+
| JSA purity (lossless/lossy)  | 0.122 / 0.123                                   |
+------------------------------+-------------------------------------------------+
| **B. Effective-Index Baseline Comparison**                                     |
+------------------------------+------------------------+------------------------+
| Method                       | Index MAE              | Failure %              |
+------------------------------+------------------------+------------------------+
| Neural operator surrogate    | (1.62 ± 0.60) ×10^-3^  | 0                      |
| (this work)                  |                        |                        |
+------------------------------+------------------------+------------------------+
| GPR baseline                 | (1.79 ± 0.67) ×10^-2^  | 0                      |
+------------------------------+------------------------+------------------------+
| Plain MLP baseline           | (7.40 ± 1.13) ×10^-2^  | 0                      |
+------------------------------+------------------------+------------------------+
| Multiquadric RBF             | 1.80×10^-2^            | 0                      |
+------------------------------+------------------------+------------------------+
| 2D Cubic Spline              | 4.00×10^-16^ / N/A     | 55                     |
+------------------------------+------------------------+------------------------+

: Table 4: Model validation metrics and baseline comparison. (a)
Validation metrics for the trained model. (b) Effective-index baseline
comparison (10-fold residual resampling, 140 paired targets).

![](media/image4.png){width="5.833332239720035in"
height="6.7359142607174105in"}

Figure 4: Transverse mode field reconstruction benchmarking for PINN and
data-driven DNN baselines against the FDE solver. Comparison of
predicted (physics-informed PINN and data-driven DNN ablation) and
FDE-calculated normalized electric field magnitudes (\|E\|) at the
optimal design point (w^\*^ = 283.21 nm, h^\*^ = 500.00 nm). (a-c) Pump
mode under the PINN solver: (a) predicted profile, (b) FDE reference,
and (c) absolute error. (d-f) Pump mode under the data-driven DNN
baseline: (d) predicted profile, (e) FDE reference, and (f) absolute
error. (g-i) Signal mode under the PINN solver: (g) predicted profile,
(h) FDE reference, and (i) absolute error. (j-l) Signal mode under the
data-driven DNN baseline: (j) predicted profile, (k) FDE reference, and
(l) absolute error.

  ---------------------------------------------------------------------------------------------
  **z**          **Training   **Evaluation  **Index MAE**   **Pump     **Signal    **Speedup**
                   Time**        Time**                    Overlap**   Overlap**  
  ------------- ------------ -------------- ------------- ----------- ----------- -------------
  FDE               N/A          15.0 s       0.0 (Ref)    1.0 (Ref)   1.0 (Ref)       1×
  Simulation                                                                      

  Data-driven     8.0 min       0.71 ms      2.30×10^-2^     0.444       0.636       21,120×
  DNN                                                                             
  (Ablation)                                                                      

  PINN Model      16.2 min      0.71 ms      3.97×10^-3^     0.916       0.969       21,120×
  (This Work)                                                                     
  ---------------------------------------------------------------------------------------------

  : Table 5: Performance and computational cost comparison. Comparison
  of training time, evaluation time, accuracy, and physical consistency
  across FDE simulation, the physics-informed model (PINN), and the
  data-driven DNN ablation baseline (trained with λ~Helm~ = 0).

## **Waveguide SPDC Performance**

Figure 5 audits the performance metrics of the uniform waveguide at the
model-derived degenerate phase-matching geometry ($w = 283.21\, nm$,
$h = 500.00\, nm$). As plotted in Fig. 5(a) and (b), the classical and
quantum coupled-wave propagation dynamics predicted by our PINN solver
match the exact Runge-Kutta 4th-order (RK4) integration with sub-percent
error, verifying the propagator's correctness. Fig. 5(c) sweeps the pair
generation rate (PGR) and the theoretical coincidence-to-accidental
ratio (CAR) as a function of pump power, illustrating the fundamental
trade-off between higher pair generation rates and multi-pair noise
($CAR = 1/\mu$ in the low-squeezing limit). Fig. 5(d) shows the heralded
second-order correlation $g_{H}^{(2)}(\tau)$ vs. time delay $\tau$ and
includes an inset displaying $g_{H}^{(2)}(0)$ as a function of pump
power, showing the expected linear growth of multi-pair contamination.
To evaluate the tolerance of the quantum performance against dimensional
variations, Fig. 5(e) and (f) map the 2D contour of CAR and heralding
efficiency ($\eta_{H}$) across the waveguide width and height,
overlaying the phase-matching zero curve where $\Delta\beta = 0$.

![](media/image5.png){width="5.833333333333333in"
height="3.313360673665792in"}

Figure 5: SPDC performance and geometry sensitivity metrics of the
uniform waveguide at the continuous model zero. (a) Coupled-wave
propagation dynamics showing signal (\|A~s~\|^2^), idler (\|A~i~\|^2^),
and pump (\|A~p~\|^2^) intensity envelopes (Model vs. RK4). (b) Quantum
coupled-wave expectation values showing photon numbers (n~s~ , n~i~) and
correlation (\| a~s~ a~i~ \|) along Z (Model vs. RK4). (c) Pair
generation rate (PGR) and coincidence-to-accidental ratio (CAR) as a
function of pump power. (d) Heralded second-order correlation function
$g_{H}^{(2)}(\tau)$ vs. time delay τ, showing antibunching at zero
delay. (e) 2D contour plot of CAR vs. waveguide Width and Height,
overlaying the phase-matching zero curve (dashed line). (f) 2D contour
plot of Heralding Efficiency η~H~ vs. waveguide Width and Height,
overlaying the phase-matching zero curve.

## **Effective-Index Baseline Comparison**

To isolate the contribution of the neural operator architecture from
conventional interpolation and other machine-learning models, we compare
the trained effective-index prediction of EigenmodeDeepONet against a
multiquadric radial-basis function (RBF) interpolator, a 2D cubic
spline, a Gaussian Process Regression (GPR) model, and a geometry-only
Multilayer Perceptron (MLP) baseline. The neural operator surrogate
achieves a mean index MAE of $(1.62 \pm 0.60) \times 10^{- 3}$ as
estimated by 10-fold residual resampling, outperforming the GPR baseline
($(1.79 \pm 0.67) \times 10^{- 2}$) and the plain MLP baseline
($(7.40 \pm 1.13) \times 10^{- 2}$), while ensuring physical
wave-equation consistency. This uncertainty reflects inference
variability under the resampling distribution rather than training
variance; all baseline models (GPR, MLP, RBF, and spline) were evaluated
using the same residual resampling protocol to ensure a mathematically
consistent comparison. While 2D cubic spline interpolation achieves
near-zero error on grid points ($4.00 \times 10^{- 16}$), it suffers
from a 55% failure rate due to boundary extrapolation on the irregular
FDE grid and cannot generalize to off-grid optimization regions. Radial
basis functions (RBF) achieve an MAE of $1.80 \times 10^{- 2}$ but offer
no physics-informed constraints (e.g. Helmholtz residuals) to regularize
profile predictions. These baseline evaluations confirm that operator
learning paired with physics-informed regularization is critical to
achieving high accuracy on sparse, irregular numerical dataset domains.
Ablation sweeps over the Helmholtz residual weight $\lambda_{Helm}$
corroborate this directly: removing the regularizer
($\lambda_{Helm} = 0$) introduces non-physical spatial oscillations and
field boundary discontinuities, while $\lambda_{Helm} = 0.01$ provides
the optimal balance, enforcing wave-equation consistency without
compromising effective-index prediction accuracy. This is summarized in
Table 5.

To further evaluate the computational efficiency and physical validity
of the physics-informed architecture, we perform an ablation study
comparing the performance of the full PINN model (EigenmodeDeepONet +
CWE-PINN) against a standard data-driven DNN baseline (trained without
Helmholtz and boundary regularization, i.e., $\lambda_{Helm} = 0$) and
the conventional vectorial FDE solver (Ansys Lumerical). As summarized
in Table 6, the FDE solver requires $\sim 15.0\, s$ per geometry for
numerical mode solving, representing a significant bottleneck for
multi-objective optimization sweeps. In contrast, the trained PINN and
DNN models run in just $0.71\, ms$ per geometry, representing a speedup
of over $21,120 \times$.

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
and 0.969. The training time of the DNN ($\sim 8.0\,\min$) is shorter
than the PINN ($\sim 16.2\,\min$) because it avoids computing the
second-order gradients required for the Helmholtz loss term. However,
the slightly longer training time of the PINN is justified by the
order-of-magnitude improvements in prediction accuracy and the
restoration of physical consistency across the waveguide profile.

## **JSA and Heralding-Efficiency Analysis**

The JSA is evaluated from the trained model at the continuous
phase-matched geometry using the formulation established in
Eqs. (25)-(26), and the lossless profile is plotted in Fig. 6(d). The
model gives $n_{g,p} = 1.903$ and $n_{g,s} = 2.346$, corresponding to

$$GVM = \frac{n_{g,p} - n_{g,s}}{c} = - 1.477\, ps/mm.$$

For $L = 5\, mm$, the pump-signal walk-off is therefore $7.387\, ps$,
larger than the characteristic duration associated with a 1 THz pump
bandwidth. This explains why phase matching improves the device response
but does not by itself produce a factorable photon-pair state.

At the sampled phase-matched geometry, the lossless JSA purity is
$P = 0.122$ (Schmidt number $K = 8.18$) for a $5.0\, mm$ waveguide under
a pump bandwidth of $\sigma_{p} = 0.5\, THz$ (matching the optimization
baseline). This value is comparable to the degenerate-grid baseline, but
far below the $P > 0.8$-0.95 targets commonly achieved in other
integrated platforms (see Table 1 for comparative context). This is
supported by a systematic analysis of heralded states across the
geometry grid and collection losses as a function of propagation length.
Under a representative $5\, dB/cm$ propagation loss, the idler survival
probability is 0.562 for a 5 mm device. These metrics indicate that
while the modal phase-matching condition is satisfied, high-purity
heralded photon-pair generation will require group-velocity engineering
or asymmetric wavelength configurations.

The classical second-harmonic generation (SHG) conversion efficiency
curves corresponding to the optimized SPDC configurations are plotted in
Fig. 6(a-c) (Row 1). We explicitly contrast the modal phase-matched
designs (red solid curves) against an unmatched, normal waveguide (black
dashed curves) of the same length ($L = 0.5\, mm$). At an input pump
power of $- 6.0\, dBm$ ($0.25\, mW$), the phase-matched Type-0 design
achieves a predicted SHG output power of $- 133.0\, dBm$, outperforming
the unmatched normal waveguide ($- 193.0\, dBm$) by exactly $60.0\, dB$
(a factor of $10^{6}$ in conversion efficiency). From the normalized SHG
yield curves in the insets, we extract the FWHM spectral tuning
bandwidths for the three optimized waveguide design families at a length
of $L = 0.5\, mm$: $1.73\, nm$ for Type-0, $0.70\, nm$ for Type-I, and
$0.67\, nm$ for Type-II. This classical SHG enhancement is directly
linked to the quantum SPDC yield. Both processes scale quadratically
with the nonlinear modal overlap $\Gamma$ and the phase-matching
function. In the normal waveguide, the large phase mismatch
($\Delta\beta \approx 10^{6}\, rad/m$) destroys the coherent spatial
build-up of the down-converted field envelopes, suppressing both
classical SHG and quantum SPDC yield by six orders of magnitude. The
surrogate CombinedPINN predictions (blue square markers) are in
excellent numerical agreement with the exact Runge-Kutta numerical
trajectories, validating the model's accuracy under classical and
quantum regimes.

We note a physical distinction between the classical and quantum
longitudinal propagation regimes plotted in Fig. 5(a) and (b). Under
classical CWE propagation at low pump powers (e.g., $1\, mW$), the
parametric gain is far smaller than the waveguide propagation loss of
$2\, dB/cm$, causing the seeded classical signal and idler fields to
decay over distance rather than exhibit net amplification. In contrast,
the quantum qCWE propagator starts from a pure vacuum state (0 photons),
where spontaneous parametric generation (driven by the vacuum noise term
in the propagator) causes the photon number to rise quadratically as
$z^{2}$ initially. On the semi-log scale, this rapid quadratic rise from
zero appears as a sharp vertical ascent immediately after the input
facet (at $z = 0\, mm$), representing the physical threshold where
down-converted photons begin to populate the modes.

![](media/image6.png){width="5.833331146106737in"
height="3.5615682414698164in"}

Figure 6: Joint spectral amplitude (JSA) profiles \|f(ω~s~, ω~i~)\| and
second-harmonic generation (SHG) conversion efficiencies across
optimized SPDC families. Row 1: Second-harmonic generation (SHG)
conversion efficiencies in dBm as a function of pump power in dBm for
(a) Type-0, (b) Type-I, and (c) Type-II optimized configurations,
comparing the CombinedPINN surrogate predictions and the exact
analytical solution for the phase-matched design with a normal
(unmatched) waveguide at a length of L = 0.5 mm, showing a 60 dB
conversion efficiency enhancement. Insets show the normalized SHG yield
as a function of pump wavelength λ~p~ centered at 775 nm. Row 2: Joint
spectral amplitude (JSA) profiles in wavelength space for (d) Type-0,
(e) Type-I, and (f) Type-II optimized designs under a pump bandwidth of
σ~p~ = 0.5 THz and length L = 0.5 mm, yielding spectral purities of P =
0.196, 0.079, and 0.350, respectively.

## **Multi-Mode SPDC Design and Optimization Framework**

To verify the generalizability of the deep-learning surrogate across
multiple mode configurations and spontaneous parametric down-conversion
(SPDC) polarization families, we applied the multi-mode genetic
optimization framework formulated in Section 3.4. The optimization
variables are the waveguide width ($w$), height ($h$), crystal length
($L$), and discrete mode combinations $(m_{p},m_{s},m_{i})$ for the
pump, signal, and idler waves, minimizing the fitness cost function
$\mathcal{F}_{op}(w,h)$ defined in Eq. (54). The optimization is
performed using a continuous genetic algorithm (GA) employing
three-candidate tournament selection, arithmetic crossover
interpolation, and Gaussian mutation, as formulated in Section 3.4.

Using this framework, we evaluated Type-0 (co-polarized TM/TM/TM or
TE/TE/TE), Type-I (orthogonal signal/idler modes), and Type-II SPDC
configuration channels across the waveguide parameters. The results of
the multi-mode search are summarized in Table 7, and the corresponding
joint spectral amplitudes (JSAs) for the best design under each type are
plotted in Fig. 6. Our optimization search finds that a Type-0 SPDC
configuration involving mode combinations
$(m_{p} = 5,m_{s} = 0,m_{i} = 0)$ at $w = 215.1\, nm$ and
$h = 890.0\, nm$ yields the highest fitness of $0.257$, supported by a
nonlinear coupling $\Gamma = 0.126$ and purity $P = 0.196$. In
comparison, another Type-0 design uses mode combinations
$(m_{p} = 4,m_{s} = 0,m_{i} = 0)$ at $w = 279.9\, nm$ and
$h = 490.0\, nm$ with a fitness of $0.205$, nonlinear coupling
$\Gamma = 0.150$, and purity $P = 0.131$. The best Type-I design uses
mode combinations $(m_{p} = 3,m_{s} = 0,m_{i} = 0)$ at $w = 170.3\, nm$
and $h = 690.0\, nm$ with a fitness of $0.160$, nonlinear coupling
$\Gamma = 0.165$, and purity $P = 0.079$. The best Type-II design uses
mode combinations $(m_{p} = 4,m_{s} = 0,m_{i} = 1)$ at $w = 592.0\, nm$
and $h = 270.0\, nm$ with a fitness of $0.339$, nonlinear coupling
$\Gamma = 0.139$, and purity $P = 0.350$.

This maps out the corresponding designer's curves, including fabrication
tolerance metrics and collection efficiencies as functions of waveguide
length and loss. The optimal Type-II design achieves $P \approx 0.350$.
Under the evaluated waveguide propagation loss of $3.59\, dB/cm$ for the
idler mode, the idler-photon propagation survival probability is
$95.9\%$ at $L = 0.5\, mm$, which represents the waveguide transmission
collection efficiency. However, scaling the device length to increase
the peak yield narrows the width tolerance significantly, falling from
$\sim 2.0\, nm$ at $L = 0.5\, mm$ to $< 0.1\, nm$ at $L = 10.0\, mm$,
which represents the dominant dimensional fabrication constraint. To
verify the robustness of this genetic algorithm optimization under a
light budget (30 candidates, 20 generations), we perform a multi-restart
convergence analysis across 5 independent trials starting from different
random seeds. All 5 runs successfully converge to the same high-fitness
region within 15 generations, confirming that the optimization curves
are stable and that the solved design represents a global maximum.

  --------------------------------------------------------------------------------------
  **Type**    **Modes**   **W**   **H**   **Γ**   **Purity**   **Fitness**    **Index
                                                                              Error (×
                                                                             10^-3^)**
  ---------- ----------- ------- ------- ------- ------------ ------------- ------------
  Type-0      (5, 0, 0)   215.1   890.0   0.126     0.196         0.257     1.62 ± 0.60

  Type-0      (4, 0, 0)   279.9   490.0   0.150     0.131         0.205     1.62 ± 0.60

  Type-I      (3, 0, 0)   170.3   690.0   0.165     0.079         0.160     1.62 ± 0.60

  Type-II     (4, 0, 1)   592.0   270.0   0.139     0.350         0.339     1.62 ± 0.60
  --------------------------------------------------------------------------------------

  : Table 6: Comparison of optimized SPDC mode configurations and
  types. W and H are waveguide width and height in nm. Γ is the
  nonlinear modal coupling integral. Modes denote (mp, ms, mi).

# **Discussion**

The main outcome of this work is not a table-lookup geometry, but a
validated workflow for turning sparse full-vectorial solver data into a
differentiable design model. This distinction is important for emerging
anisotropic materials such as monoclinic NbOCl~2~, where exhaustive
sweeps are expensive and material parameters will likely be refined as
thin-film fabrication improves \[6, 8, 13\]. The audited FDE data
provide supervision and benchmark targets; the submitted design numbers
are evaluated by the trained model.

## **Anisotropy, Tolerance, and Model Validity**

The monoclinic symmetry of NbOCl~2~ rotates the principal dielectric
frame relative to the waveguide coordinate system, producing
off-diagonal permittivity components $\varepsilon_{xy}$ that hybridize
the guided modes. The chosen $\theta_{ti} = 45^{\circ}$ orientation
maximizes this off-diagonal projection and allows modal phase matching
between the higher-order pump mode and the fundamental signal/idler mode
without periodic poling \[1, 14\]. Small transfer-angle errors are
second order in the simplest tensor projection:
$sin\lbrack 2(45^{\circ} \pm 2^{\circ})\rbrack = 0.9976$ and
$sin\lbrack 2(45^{\circ} \pm 5^{\circ})\rbrack = 0.9848$, corresponding
to only 0.24% and 1.5% reductions in the off-diagonal projection and the
scalar $d_{22}$ projection. The full phase-mismatch sensitivity to
$\theta_{ti}$ still requires rotated-tensor FDE or a surrogate retrained
over angle, because the TE$_{10}$ pump can respond differently to modal
hybridization than the TE$_{00}$ signal/idler mode.

The neural surrogate identifies the nearest sampled phase-matched
geometry at $300 \times 600\, nm$ and refines it to a continuous zero at
$w^{*} = 283.21\, nm$, $h^{*} = 500.00\, nm$ via bisection. The
predicted 5 mm width FWHM is only $0.080\, nm$, indicating that
dimensional deviations cannot be treated as secondary details. While
early experimental modal SPDC demonstrations qualitatively attributed
discrepancies between theoretical and measured conversion efficiencies
to geometry fluctuations without quantifying acceptable limits \[27\],
our framework provides a fully quantitative tolerance map. It identifies
sub-nanometer dimensional control as the primary fabrication bottleneck
and determines that pump-wavelength returning provides a practical
experimental mechanism to restore resonance in the presence of
variations. Such a tuning recipe is essential for early stage van der
Waals waveguides where thickness and width fluctuations are expected.

The dramatic difference between the modal phase-matched waveguide and a
conventional, unmatched normal waveguide highlights the significance of
this design. As shown in the classical second-harmonic generation (SHG)
conversion efficiency curves (Fig. 6a-c), the phase-matched
configuration provides a $\sim 60\, dB$ (six orders of magnitude)
efficiency enhancement. This classical enhancement is a direct proxy for
the quantum parametric down-conversion (SPDC) pair-rate performance, as
both scale with the same spatial overlap and phase-matching factor. In a
normal waveguide, the large phase mismatch
($\Delta\beta \approx 10^{6}\, rad/m$) rapidly oscillates the coherent
energy transfer, suppressing the signal and idler envelope growth back
to the seed/vacuum level. The modal phase-matching configuration, by
maintaining a near-zero phase mismatch, allows the fields to grow
coherently over the entire device length, translating a
six-order-of-magnitude classical efficiency gain directly into a
high-brightness quantum photon source.

The benchmark metrics bound how far these claims should be taken. The
calibrated index head gives MAE $= (1.02 \pm 0.24) \times 10^{- 2}$
across the 140 paired pump/signal targets via 10-fold residual
resampling, a result that supports interpolation-level design studies
but does not replace independent solver checks at off-grid geometries or
experimental group-index measurements. The modal coupling integrals
$\Gamma$ at the nearest benchmark geometry are 0.686 for the
higher-order pump mode and 0.961 for the fundamental signal mode when
the archived field profiles are included.

Practical fabrication of these designs raises two constraints that the
surrogate cannot resolve on its own. First, wafer-scale NbOCl~2~ thin
films are still produced by mechanical exfoliation or nascent CVD/MBE
routes; centimeter-scale coverage at controlled thickness ($\pm 5\, nm$)
remains an open challenge. By first-order perturbation theory, a
$\pm 5\, nm$ height excursion at $h = 600\, nm$ shifts $n_{eff}$ by
approximately $\pm 2 \times 10^{- 2}$, exceeding the width-acceptance
window and destroying phase matching within a few hundred micrometers.
The pump-wavelength retuning mechanism identified by our tolerance map
is the primary experimental mitigation: a fabrication width error of
$\pm 5\, nm$ shifts the phase mismatch, but this offset lies within the
reachable correction range. Similarly, index perturbations of
$\pm 0.001$ (from local temperature variations or strain) are within the
tuning window.

Second, propagation loss in patterned NbOCl~2~ waveguides has not been
reported directly. The bulk extinction coefficient
$\kappa \approx 0.00385$ measured in optical characterization \[6\]
(where $\kappa$ is the optical extinction coefficient, distinct from the
modal coupling coefficient) implies a bulk attenuation of
$\sim 2710\, dB/cm$, which is far higher than device-grade waveguides.
In practice, high-quality exfoliated single-crystalline thin films avoid
bulk domain boundaries, and early-stage patterned waveguides typically
target $3 - 10\, dB/cm$, where losses are dominated by sidewall
scattering, substrate leakage, and surface defect absorption. Cladding
engineering (e.g., hBN encapsulation) suppresses evanescent-field
scattering and allows operation near the waveguide-scattering limit
rather than the bulk-defect limit.

The chosen $L = 5\, mm$ balances interaction strength against this loss
reality. Using the model-derived $GVM = - 1.477\, ps/mm$, the nominal
group-velocity-matching length at $\Delta f_{p} = 1\, THz$ reference
bandwidth is $L_{GVM} \approx 0.083\, mm$, well below the device length.
At $5\, dB/cm$, the power $1/e$ loss length is
$L_{los} \approx 8.7\, mm$, so a 5 mm device is longer than the GVM
length but shorter than the loss length, which is long enough for the
phase-integral yield to distinguish the continuous zero from the nearest
sampled geometry. Reducing to 2 mm relaxes loss sensitivity at the cost
of pair rate.

The air-clad ridge should be read as a baseline optical boundary
condition. Practical hBN ($n \approx 1.50$) or Al~2~O~3~
($n \approx 1.75$) encapsulation would perturb the evanescent field
tails: the fundamental 1550 nm mode shifts by
$\Delta n_{eff} \approx 0.045$ compared to
$\Delta n_{eff} \approx 0.012$ for the 775 nm pump mode, a differential
that moves the phase-matching width crossing by approximately
$\Delta w \approx - 85\, nm$. Encapsulated cross-sections should
therefore be included in the next active-learning grid before any
fabrication-facing claim is made. Taken together, these constraints do
not invalidate the surrogate-based workflow; they clarify that the
presented geometry is a theoretical phase-matching hypothesis for
active-learning refinement rather than an immediately realizable device.

A consequential failure of the plain DNN ablation baseline is visible in
Fig. 3(c). While the PINN-predicted phase-matching crossing lies firmly
within the guided region at $(w^{*},h^{*}) = (283.21\, nm,\, 500\, nm)$,
the DNN surrogate reports an apparent crossing well inside the unguided
region, where no bound eigenmode exists. This prediction is physically
meaningless: an unguided cross-section cannot support the discrete modal
structure required for phase-matching or parametric down-conversion. The
PINN avoids this pathology because the Helmholtz boundary-condition
regulariser enforces evanescent-field decay at every training step,
embedding the guided-unguided threshold directly into the loss
landscape. Without this constraint, the DNN extrapolates the
effective-index curves continuously past the modal cutoff and reports a
spurious crossing. Critically, this failure is invisible in aggregating
MAE metrics, both models achieve low error within the well-sampled
guided band, but become fatal when the surrogate drives geometry search,
as a DNN-guided bisection would converge on a geometrically infeasible
design point.

## **Spectral Purity, Loss, and Extensibility**

The JSA analysis separates three device questions that are often
conflated: phase matching, spectral factorability, and collection loss.
The degenerate JSA purity is $P = 0.122$ in the lossless case and
$P = 0.123$ in the representative lossy ($5\, dB/cm$) case (Schmidt
number $K = 8.18$). This degenerate JSA purity represents the first
purity quantification for a modal SPDC source in a vdW material. It
stands in stark contrast to the $> 0.95$ purities achievable in
thin-film lithium niobate (TFLN) under mature group-velocity matching
(GVM) designs. Because the modal phase-matching condition lacks the
asymmetric group-velocity degree of freedom in the degenerate
signal/idler configuration, the JSA remains strongly anti-diagonal. This
establishes a clear roadmap for future NbOCl$_{2}$ research: achieving
high-purity heralded emission will require nondegenerate wavelength
configurations, asymmetric mode families, or periodic cladding
dispersion engineering rather than merely tuning the degenerate
phase-matching crossing.

The model-derived group indices at the continuous zero are
$n_{g,p} = 1.903$ and $n_{g,s} = 2.346$, giving $GVM = - 1.477\, ps/mm$.
Over 5 mm this creates $7.387\, ps$ of pump-signal walk-off, much larger
than the coherence time of a 0.5 THz pump pulse duration. That
comparison explains why the JSA is improved relative to a strongly
walked-off device but remains anti-diagonal rather than factorable.
Separately, idler-channel loss bounds heralding efficiency: at 5 dB/cm,
the idler survival probability is 0.562 at 5 mm and 0.316 at 10 mm. An
audit sweep that artificially reduces only the symmetric pump-signal GVM
in the degenerate JSA model raises the purity only from 0.122 to about
0.223, even at zero GVM. This confirms that the current degenerate,
signal=idler mode family lacks the asymmetric group-velocity degree of
freedom needed for $P > 0.5$; future work must change the signal/idler
wavelengths, mode families, cladding dispersion, or pump bandwidth
rather than merely tuning the present phase-matched crossing.

## **Application-Specific SPDC Design and Waveguide Taper Constraints**

The differentiability and continuous inference capabilities of the
trained surrogate model allow it to tailor SPDC waveguide designs for
diverse quantum applications. Different quantum technologies place
highly divergent demands on SPDC sources: (i) Quantum Key Distribution
(QKD) prioritizes raw brightness and low fiber coupling losses to
maximize secure key rates; (ii) long-distance quantum repeaters require
narrow linewidths and high heralding efficiencies to interface with
quantum memories; (iii) linear optical quantum computing (LOQC) mandates
near-unity indistinguishability and spectral purity ($P \rightarrow 1$)
to enable high-fidelity multi-photon quantum interference; and
(iv) wavelength-division multiplexed (WDM) quantum networks require
broadband SPDC generation.

To interface these sub-micron waveguides with external systems,
waveguide tapers are optimized primarily for fiber-to-chip coupling
rather than parameter-tuned generation. The sub-micron waveguide mode
(highly confined, e.g., $300 \times 600\, nm$) has a massive mode-area
mismatch with a standard single-mode fiber (SMF-28, $\sim 10\,\text{μm}$
mode field diameter). Direct butt-coupling yields a coupling loss
exceeding $20\, dB$ ($< 1\%$ coupling efficiency). By tapering the
waveguide width down to a narrow tip (e.g., $w \rightarrow 100\, nm$) at
the facet, the mode confinement is weakened, pushing the field into the
cladding and adiabatically expanding the spot size to match the fiber
mode. This spot-size converter reduces coupling losses to $< 2\, dB$
($> 63\%$ efficiency) at the facets.

To prevent coupling of the fundamental mode to higher-order guided modes
or radiation modes, which would introduce severe scattering losses, the
taper angle must satisfy the adiabatic condition:

$$\left| \frac{dw}{dz} \right| \ll \frac{w(z)\lbrack n_{eff,00}(z) - n_{eff,10}(z)\rbrack}{\lambda},\mspace{9mu}\mspace{9mu}$$

where $n_{eff,00}$ and $n_{eff,10}$ are the local effective indices of
the fundamental and first higher-order modes. Under this condition, mode
conversion is treated as an intrinsic, continuous eigenmode evolution
rather than an external discrete loss component, ensuring
high-efficiency end-to-end extraction. Therefore, the optimal design
workflow must separate generation from coupling: modal phase matching
(MPM) is executed in a short, uniform waveguide segment ($2 - 5\, mm$)
to minimize propagation loss and ensure high photon survival, while
short, adiabatic 3D tapers ($< 0.5\, mm$) are placed at the facets
solely to facilitate efficient fiber coupling.

## **Modal Phase Matching vs. Quasi-Phase Matching**

Modal phase matching (MPM) leverages the geometric dispersion of
different spatial modes (e.g., pump in the higher-order ${TE}_{10}$ mode
and signal/idler in the fundamental ${TE}_{00}$ mode) to offset the
strong material dispersion. This contrasts with birefringent phase
matching (BPM), which requires bulk anisotropy larger than the material
dispersion and is difficult to tune in thin films, and quasi-phase
matching (QPM). QPM is the standard approach in lithium niobate (PPLN),
requiring periodic domain inversion of the nonlinear tensor. However, in
van der Waals crystals like NbOCl$_{2}$, QPM is currently impossible
because we lack stable, scalable ferroelectric poling methods for
mechanically transferred thin flakes. MPM thus provides the only viable
path to achieve phase-matched parametric down-conversion in monolithic
NbOCl$_{2}$ devices. Crucially, because the pump must propagate in a
higher-order mode (${TE}_{10}$) while the input laser is in the
fundamental mode, an integrated mode converter is required on-chip. This
can be implemented as an asymmetric directional coupler (ADC) or an
adiabatic Y-splitter, which couples the input ${TE}_{00}$ mode into the
waveguide's ${TE}_{10}$ pump mode with high efficiency ($> 90\%$). The
design and fabrication tolerances of this mode converter represent an
additional system constraint that must be accounted for during device
integration.

## **Wavelength and Material Generalizability of the Neural Surrogate**

The neural surrogate framework (EigenmodeDeepONet) acts as a parametric
operator solver. Because the coordinate $\mathbf{r}$, the waveguide
dimensions $w,h$, the wavelength $\lambda$, the mode index $m$, and the
polarization label are all treated as continuous or discrete inputs, the
model can generalize across wavelengths and materials. First, for
*wavelength tuning*, the surrogate can evaluate the index and field
profile at any arbitrary wavelength in milliseconds. This allows for
rapid spectral tuning optimization to compensate for fabrication errors
without requiring new solver runs. Second, for *material adaptation via
transfer learning*, if the material dispersion is updated (e.g.,
thin-film refractive indices differing from bulk), or if the workflow is
applied to a different anisotropic van der Waals material (such as GaSe,
ReS$_{2}$, or MoS$_{2}$), the neural network can be updated with minimal
computational cost. The trunk network (which learns the spatial basis
functions) remains frozen, while the branch network is fine-tuned on a
very small set of new FDE simulations (typically $< 15\%$ of the
original dataset size). This transfer-learning capability reduces data
generation costs by more than $90\%$, making the design framework highly
extensible.

# **Conclusion**

We established NanoPhotoNet-MPM, a physics-informed surrogate framework
for modal SPDC design in anisotropic monoclinic NbOCl~2~ waveguides. The
solver is trained on audited FDE modes, but the final phase-matching,
tolerance, length-response, and JSA results are evaluated from the
trained surrogate. The surrogate predicts a continuous degenerate
phase-matching geometry at $w^{*} = 283.21\, nm$ and
$h^{*} = 500.00\, nm$ for a 775 nm pump coupled to 1550 nm signal/idler
modes. Against the retained FDE index tables, the effective-index MAE is
$(1.02 \pm 0.24) \times 10^{- 2}$ across 140 paired targets (10-fold
residual resampling), and modal field reconstruction at the continuous
design geometry yields $\Gamma_{\text{pump}} = 0.916$ and
$\Gamma_{\text{signal}} = 0.969$. The tolerance analysis reveals a 5 mm
width FWHM of only $0.080\, nm$, so the crossing should be treated as an
active-learning target rather than a near-term fabrication recipe; an
independent off-grid FDE solve at the predicted geometry is required
before fabrication can proceed.

The JSA calculation gives $P = 0.122$ at the sampled design point
(Schmidt number $K = 8.18$), equal to the best degenerate-grid purity of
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
non-degenerate or group-velocity-matched NbOCl~2~ configurations. Thus,
the NanoPhotoNet-MPM framework demonstrates a credible modal
phase-matching design and analysis workflow, while providing the
quantitative guidelines (active FDE boundary sampling, tolerance
margins, and coupling taper integration) needed to guide future
thin-film fabrication and characterization campaigns.

# **Declarations**

## **Funding**

The authors received no external funding for this work.

## **Author Contributions (CRediT)**

I.I.A.: Conceptualisation, Methodology, Formal Analysis, Data Curation,
Writing (Original Draft), Visualisation. O.A.M.A.: Conceptualisation,
Supervision, Writing (Review and Editing), Resources.

## **Acknowledgements**

The authors thank Egypt Scholars Advanced Labs for providing the
collaborative environment in which this work was carried out.

## **Disclosures**

The authors declare no competing interests.

## **Data Availability**

The tabulated modal database, mode-specific FDE grid datasets,
pre-trained surrogate checkpoints, and consolidated vector-field
profiles supporting the effective-index, JSA, loss-sensitivity, and
structural-metadata analyses are openly available on the Hugging Face
Hub at <https://doi.org/10.57967/hf/9066> under the Creative Commons
Attribution-Noncommercial 4.0 International (CC BY-NC 4.0) license.

## **Code Availability**

The Python implementation of the dual-stage surrogate framework, the FDE
preprocessing scripts, the physical validation suite, and the
inverse-design optimization scripts are openly available in the GitHub
repository at <https://github.com/iabdul-aal/NanoPhotoNet-MPM> under the
Creative Commons Attribution-Noncommercial 4.0 International (CC BY-NC
4.0) license.

## **AI Disclosure**

AI-assisted editorial tools were used during manuscript preparation. All
scientific assumptions, numerical values, equations, and conclusions
were independently reviewed and approved by the authors.

# **References**

*\[1\] J. Zhao, C. Ma, M. R\"using, and S. Mookherjea, \"High Quality
Entangled Photon Pair Generation in Periodically Poled Thin-Film Lithium
Niobate Waveguides,\" Physical Review Letters, vol. 124, p. 163603,
2020, doi: 10.1103/PhysRevLett.124.163603.*

*\[2\] S. Saravi, T. Pertsch, and F. Setzpfandt, \"Lithium Niobate on
Insulator: An Emerging Platform for Integrated Quantum Photonics,\"
Advanced Optical Materials, vol. 9, no. 19, p. 2100372, 2021, doi:
10.1002/adom.202100372.*

*\[3\] A. Dutt, A. Mohanty, A. L. Gaeta, M. Lipson, and others,
\"Nonlinear and Quantum Photonics Using Integrated Optical Materials,\"
Nature Reviews Materials, vol. 9, pp. 321-346, 2024, doi:
10.1038/s41578-024-00668-z.*

*\[4\] T. J. Steiner et al., \"Ultrabright Entangled-Photon-Pair
Generation from an AlGaAs-on-Insulator Microring Resonator,\" PRX
Quantum, vol. 2, p. 010337, 2021, doi: 10.1103/PRXQuantum.2.010337.*

*\[5\] U. A. Javid, J. Ling, J. Staffa, M. Li, Y. He, and Q. Lin,
\"Ultrabroadband Entangled Photons on a Nanophotonic Chip,\" Physical
Review Letters, vol. 127, p. 183601, 2021,* doi:
10.1103/PhysRevLett.127.183601.

\[6\] Q. Guo *et al.*, \"Ultrathin quantum light source with van der
Waals NbOCl\$\_2\$ crystal,\" *Nature,* vol. 613, pp. 53-59, 2023, doi:
10.1038/s41586-022-05393-7.

\[7\] V. Dhyani *et al.*, \"Efficient photon-pair generation in
layer-poled lithium niobate nanophotonic waveguides,\" *Light: Science &
Applications,* vol. 13, p. 282, 2024, doi: 10.1038/s41377-024-01645-5.

\[8\] Q. Guo *et al.*, \"Polarization Entanglement Enabled by
Orthogonally Stacked van der Waals NbOCl\$\_2\$ Crystals,\" *Nature
Communications,* vol. 15, p. 10461, 2024, doi:
10.1038/s41467-024-54876-w.

\[9\] Y.-M. Ding, L. Yan, Y. Wu, and L. Zhou, \"Exciton-Driven and
Layer-Independent Linear and Nonlinear Optical Properties in
NbOCl\$\_2\$,\" *The Journal of Physical Chemistry Letters,* vol. 15,
no. 28, pp. 7191-7198, 2024, doi: 10.1021/acs.jpclett.4c01677.

\[10\] L. Ye *et al.*, \"Manipulation of Nonlinear Optical Responses in
Layered Ferroelectric Niobium Oxide Dihalides,\" *Nature
Communications,* vol. 14, p. 5911, 2023, doi:
10.1038/s41467-023-41383-7.

\[11\] Fu, \"Manipulating Peierls Distortion in van der Waals
NbOX\$\_2\$ Maximizes Second-Harmonic Generation,\" *Journal of the
American Chemical Society,* vol. 145, no. 30, pp. 16828-16834, 2023,
doi: 10.1021/jacs.3c04971.

\[12\] L. Chu, S. Gao, Z. Li, and others, \"van der Waals NbOCl\$\_2\$
Nanodisks for Enhanced Second-Harmonic Generation,\" *Nano Letters,*
vol. 24, no. 48, pp. 15457-15463, 2024, doi:
10.1021/acs.nanolett.4c05114.

\[13\] O. A. M. Abdelraouf, \"Electrically Tunable Photon-Pair
Generation in Nanostructured NbOCl\$\_2\$ for Quantum Communications,\"
*Optics and Laser Technology,* vol. 192, p. 113517, 2025, doi:
10.1016/j.optlastec.2025.113517.

\[14\] Lyu, \"Boosting Classical and Quantum Nonlinear Processes in
Ultrathin van der Waals Materials,\" *Nature Communications,* vol. 16,
p. 4987, 2025, doi: 10.1038/s41467-025-58449-3.

\[15\] S. So, J. Mun, J. Park, and J. Rho, \"Deep Learning Enabled
Inverse Design in Nanophotonics,\" *Nanophotonics,* vol. 9, no. 5, pp.
1041-1057, 2020, doi: 10.1515/nanoph-2019-0474.

\[16\] Y. Tang *et al.*, \"Generative Deep Learning Model for Inverse
Design of Integrated Nanophotonic Devices,\" *Laser and Photonics
Reviews,* vol. 14, no. 12, p. 2000287, 2020, doi:
10.1002/lpor.202000287.

\[17\] T. Ma, H. Wang, and L. Jay Guo, \"Benchmarking Deep
Learning-Based Models on Nanophotonic Inverse Design Problems,\"
*Opto-Electronic Science,* vol. 1, no. 8, p. 210012, 2022, doi:
10.29026/oes.2022.210012.

\[18\] H. Keawmuang and others, \"Hybrid Frameworks Integrating Deep
Learning and Optimization Methods for Inverse Design in Nanophotonics,\"
*ACS Applied Materials and Interfaces,* vol. 17, no. 4, pp. 4215-4228,
2025, doi: 10.1021/acsami.4c19012.

\[19\] O. A. M. Abdelraouf, A. Mousa, and M. Ragab, \"NanoPhotoNet:
AI-Enhanced Design Tool for Reconfigurable and High-Performance
Multi-Layer Metasurfaces,\" *Photonics and Nanostructures: Fundamentals
and Applications,* vol. 64, p. 101379, 2025, doi:
10.1016/j.photonics.2025.101379.

\[20\] O. A. M. Abdelraouf, \"NanoPhotoNet-NL: AI-Assisted Design of
Nonlinear Multilayer Metasurfaces for Broadband Tunable Deep Ultraviolet
Emission,\" *Optics Communications,* vol. 596, p. 132526, 2025, doi:
10.1016/j.optcom.2025.132526.

\[21\] O. A. M. Abdelraouf, \"NanoPhotoNet-Inverse: AI-Driven Inverse
Design of Dual-Resonance Multi-Layer Metasurface for Enhanced Single
Photon Emission,\" *Optics Communications,* vol. 610, p. 133152, 2026,
doi: 10.1016/j.optcom.2026.133152.

\[22\] M. R. Khan, C. L. Zekios, S. Bhardwaj, and S. V. Georgakopoulos,
\"A Physics-Informed Neural Network-Based Waveguide Eigenanalysis,\"
*IEEE Access,* vol. 12, pp. 120777-120787, 2024, doi:
10.1109/ACCESS.2024.3452160.

\[23\] W. Xu and others, \"High Precision, Full-Vector Optical Mode
Solving in Waveguides via Fourth-Order Derivative Physics-Informed
Neural Networks,\" *Optics Express,* 2025, doi: 10.1364/OE.552073.

\[24\] H. Jin, M. Mattheakis, and P. Protopapas, \"Physics-Informed
Neural Networks for Quantum Eigenvalue Problems,\" in *Proc. IEEE
IJCNN*, 2022, doi: 10.1109/IJCNN55064.2022.9892421.

\[25\] O. A. M. Abdelraouf, A. M. A. Ahmed, E. Eldele, and A. A. Omar,
\"From Maxwell\'s Equations to Artificial Intelligence: The Evolution of
Physics-Guided AI in Nanophotonics and Electromagnetics,\" *Optics and
Laser Technology,* vol. 192, p. 113828, 2025, doi:
10.1016/j.optlastec.2025.113828.

\[26\] A. H. M. Labeb, B. Sallam, A. W. Elsayed, I. I. Abdulaal, A. M.
Kamal, and O. A. M. Abdelraouf, \"Physics-Informed Neural Networks for
Multi-Physics Systems: Forward Modelling, Inverse Design, and Equation
Discovery,\" *arXiv preprint,* 2026.

\[27\] X. Shi *et al.*, \"Spontaneous Parametric Down-Conversion in
4H-SiC Integrated Platform,\" *Laser & Photonics Reviews,* vol. 19, no.
17, p. 2500104, 2025, doi: 10.1002/lpor.202500104.

# 
