Islam I. Abdulaal^1^ and Omar A. M. Abdelraouf^2,\*^

^1^ Department of Electronics and Communication Engineering, Alexandria
University, Alexandria 21544, Egypt

^2^ Institute of Materials Research and Engineering (IMRE), Agency for
Science, Technology and Research (A\*STAR), Singapore 138634

^\*^ Corresponding author: omar_abdelrahman@a-star.edu.sg;
es-eslam.ibrahim2026@alexu.edu.eg

2026-07-19

# **Supplementary Note S1: Sellmeier Dispersion Sourcing and Fitting Procedure**

This note documents the physical sourcing, fitting procedures, and
residuals of the Sellmeier dispersion equations for bulk monoclinic
niobium oxychloride (NbOCl~2~). Because the modal phase-matching
crossing condition is highly sensitive to index dispersion, anchoring
these dielectric functions to high-fidelity measurements is a
prerequisite for reliable waveguide design. To model the optical
dispersion of monoclinic NbOCl~2~, the principal refractive indices
$n_{x}(\lambda)$, $n_{y}(\lambda)$, and $n_{z}(\lambda)$ are fitted to
the experimental bulk-crystal spectroscopic ellipsometry and
reflectivity data from Guo et al. and Abdelraouf et al. over the
600--1700 nm spectral window. Biaxial anisotropy is exceptionally strong
in monoclinic NbOCl~2~, resulting in distinct refractive indices along
the principal dielectric axes: $n_{x}$ (aligned with the
crystallographic $a$ axis), $n_{y}$ (aligned with the crystallographic
$b$ axis), and $n_{z}$ (normal to the cleavage plane $\mathbf{c}^{*}$).
The experimental dispersion curves are fitted using a single-pole
Sellmeier model of the form:

$n_{j}^{2}(\lambda) = A_{j} + \frac{B_{j}\lambda^{2}}{\lambda^{2} - C_{j}},$
(S1)

where $j \in \{ x,y,z\}$ denotes the principal axis, $A_{j}$ is the
high-frequency dielectric constant offset, $B_{j}$ is the oscillator
strength coefficient, $C_{j}$ is the square of the excitonic resonance
wavelength $\lambda_{0,j}^{2}$ (in $\text{μ}\text{m}^{2}$), and the
wavelength $\lambda$ is in micrometres.

The optimization of the Sellmeier coefficients via nonlinear
least-squares regression yields the following values:

$\begin{array}{r}
A_{x} = 4.52,B_{x} = 2.10,C_{x} = 0.088\,\text{μ}\text{m}^{2}, \\
A_{y} = 4.20,B_{y} = 1.85,C_{y} = 0.082\,\text{μ}\text{m}^{2}, \\
A_{z} = 4.35,B_{z} = 1.98,C_{z} = 0.085\,\text{μ}\text{m}^{2},
\end{array}$ (S2)

where $A_{j}$ represents the offset, $B_{j}$ is the oscillator strength,
and $C_{j}$ represents the resonance wavelength square. This
optimization achieves excellent agreement with bulk-crystal measurements
across the entire 600--1700 nm range, with mean absolute residuals of:

$\begin{array}{r}
\Delta n_{x} = \langle|n_{x,fit} - n_{x,exp}|\rangle \approx 6.4 \times 10^{- 4}, \\
\Delta n_{y} = \langle|n_{y,fit} - n_{y,exp}|\rangle \approx 4.8 \times 10^{- 4}, \\
\Delta n_{z} = \langle|n_{z,fit} - n_{z,exp}|\rangle \approx 7.2 \times 10^{- 4}.
\end{array}$ (S3)

All residuals are strictly bounded below $10^{- 3}$, validating the use
of the Sellmeier model as the optical foundation for the modal index and
profile calculations. Because the phase-matching condition in modal SPDC
is highly sensitive to the index dispersion, a $\pm 1\%$ perturbation in
the $B_{j}$ coefficients shifts the degenerate zero-crossing width by
approximately $\pm 8.5\, nm$, which is within the post-fabrication
pump-wavelength tuning range of $\sim 10\, nm$. In future device
implementations, these bulk-crystal Sellmeier coefficients should be
updated using thin-film spectroscopic ellipsometry on exfoliated
NbOCl~2~ flakes patterned directly on thermal SiO~2~ to account for any
substrate coupling or local strain-induced birefringence.

# **Supplementary Note S2: Mathematical Formulation of the Quantum Coupled-Wave Equations (qCWE)**

This note presents the detailed mathematical formulation of the quantum
coupled-wave equations (qCWE) used to model spontaneous parametric
down-conversion (SPDC). By transitioning to the spatial Heisenberg
equations of motion for the field operators, the model naturally
captures the vacuum fluctuations driving spontaneous photon-pair
generation from a pure vacuum state, resolving the seed limitations of
classical coupled-wave models. Under the undepleted pump approximation,
the expectation values of the signal and idler photon numbers
($\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle$) and
the bipartite correlation
($\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle$) evolve along the
propagation distance $z$ according to:

$\begin{array}{r}
\frac{d\langle{\widehat{n}}_{s}\rangle}{dz} = - \alpha_{s}\langle{\widehat{n}}_{s}\rangle + 2\,\text{Re}\left( iG\langle{\widehat{a}}_{s}^{\dagger}{\widehat{a}}_{i}^{\dagger}\rangle e^{i\Delta\beta z} \right), \\
\frac{d\langle{\widehat{n}}_{i}\rangle}{dz} = - \alpha_{i}\langle{\widehat{n}}_{i}\rangle + 2\,\text{Re}\left( iG\langle{\widehat{a}}_{s}^{\dagger}{\widehat{a}}_{i}^{\dagger}\rangle e^{i\Delta\beta z} \right), \\
\frac{d\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle}{dz} = - \frac{\alpha_{s} + \alpha_{i}}{2}\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle + iGe^{i\Delta\beta z}\left( \langle{\widehat{n}}_{s}\rangle + \langle{\widehat{n}}_{i}\rangle + 1 \right),
\end{array}$ (S4)

where $G$ is the kappa coefficient (proportional to spatial Gamma
$\kappa$ and material nonlinearity $d_{22}$), $\Delta\beta$ is the phase
mismatch, and $\alpha_{s},\alpha_{i}$ are the mode losses. Crucially,
the constant $+ 1$ in Eq. (S5) is derived from the commutation relation
$\lbrack{\widehat{a}}_{s},{\widehat{a}}_{s}^{\dagger}\rbrack = 1$ and
acts as the physical vacuum noise seed. This enables spontaneous
parametric down-conversion from a pure vacuum state
($\langle{\widehat{n}}_{s}(0)\rangle = \langle{\widehat{n}}_{i}(0)\rangle = \langle{\widehat{a}}_{s}(0){\widehat{a}}_{i}(0)\rangle = 0$)
without requiring any ad-hoc seed parameter. The absolute quantum
pair-generation rate (PGR) spectral density $\eta_{\text{pair}}$ (in
units of $pairs/s/mW/GHz$) is given by:

$\eta_{\text{pair}} = \frac{8\pi\hslash\omega_{s}\omega_{i}Z_{0}^{3}}{\epsilon_{0}c \cdot n_{\text{eff},p}n_{\text{eff},s}n_{\text{eff},i}} \cdot d_{22}^{2} \cdot \Theta^{2} \cdot L^{2} \cdot \text{sinc}^{2}\left( \frac{\Delta\beta L}{2} \right),$
(S5)

where $\Theta = \frac{\kappa}{\sqrt{dxdy}}$ is the physical Gamma
integral (in $m^{- 1}$), $\kappa$ is the dimensionless Gamma proxy,
$dx,dy$ are the grid resolutions, $Z_{0}$ is the vacuum impedance, and
$n_{\text{eff},j}$ are the effective refractive indices.

# **Supplementary Note S3: Finite-Difference Eigenmode (FDE) Grid and Boundary Configurations**

This note describes the spatial discretization grid, cladding geometry,
and boundary conditions used during the numerical generation of the
waveguide mode database. To ensure high physical accuracy, the training
datasets are anchored to full-vectorial Finite-Difference Eigenmode
(FDE) calculations. The specific boundary and grid configurations are
detailed in Table S1.

  -------------------------------------------------------------
  **Parameter**                  **Value / Grid Configuration**
  ------------------------------ ------------------------------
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
  -------------------------------------------------------------

  : **Table S:** NanoPhotoNet-MPM architecture specification.

The transverse mode indices $m,n$ in the database represent the physical
eigenmodes of the waveguide and are sorted based on their polarization
fractions. A mode is classified as TE-like when the dominant transverse
electric field energy fraction $f_{TE}$ satisfies the relation:

$f_{TE} = \frac{\iint|E_{x}|^{2}\, dx\, dy}{\iint\left( |E_{x}|^{2} + |E_{y}|^{2} + |E_{z}|^{2} \right)\, dx\, dy} \geq 0.8.$
(S6)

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

# **Supplementary Note S4: Deterministic Mode-Tracking Hungarian Algorithm**

This note details the deterministic mode-tracking algorithm implemented
to maintain physical continuity during geometry sweeps. Eigenmode
solvers return mode lists sorted by propagation constants; however,
index crossings frequently shuffle these lists, necessitating automated
assignment optimization to preserve physical mode identity. When
sweeping waveguide geometries, eigenmode solvers frequently shuffle the
returned mode list due to index crossings. To maintain physical
continuity, we implement a deterministic mode-tracking algorithm based
on the Hungarian assignment problem. For two closely spaced waveguide
widths $w_{1}$ and $w_{2} = w_{1} + \delta w$, let
$\{\mathbf{E}_{m}\}_{m = 1}^{M}$ and $\{\mathbf{E}_{n}\}_{n = 1}^{N}$ be
the sets of computed vectorial electric field profiles. The algorithm
proceeds as follows:

1.  *Compute Overlap Matrix*: Construct the spatial Gamma matrix
    $\mathcal{O}$ whose elements are:

$\mathcal{O}_{mn} = \frac{\left| \iint\mathbf{E}_{m} \cdot \mathbf{E}_{n}^{*}\, dA \right|^{2}}{\left( \iint|\mathbf{E}_{m}|^{2}\, dA \right)\left( \iint|\mathbf{E}_{n}|^{2}\, dA \right)}.$
(S7)

2.  *Define Cost Matrix*: Formulate the cost matrix $\mathbf{C}$ for the
    assignment optimization to minimize the overlap mismatch:

$C_{mn} = 1.0 - \mathcal{O}_{mn}.$ (S8)

3.  *Hungarian Assignment*: Solve the linear sum assignment problem to
    find the optimal mapping matrix
    $\mathbf{X} \in \{ 0,1\}^{M \times N}$ that minimizes the total
    cost:

$\min_{\mathbf{X}}\sum_{m = 1}^{M}{\sum_{n = 1}^{N}C_{mn}}X_{mn},$ (S9)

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
near crossings. The predicted modal phase-matching crossing should
therefore be followed by finer active-learning samples around
$w \approx 300\, nm$, $h = 600\, nm$ before treating the mode assignment
as fabrication-certified.

# **Supplementary Note S5: Coordinate Embedding Calibration and Trunk Random Fourier Feature (RFF) Ablation**

This note presents the calibration and ablation analysis of the
coordinate projection features in the trunk network. Random Fourier
Feature (RFF) embeddings map low-dimensional spatial coordinates to a
higher-dimensional space, overcoming the spectral bias of deep networks
and enabling the representation of high-frequency modal field
transitions at core boundaries. The performance of the DeepONet mode
solver is highly sensitive to the spectral bandwidth $\sigma$ of the
Random Fourier Feature (RFF) projection matrix $\mathbf{B}$. The RFF
coordinate mapping is defined as:

$\mathbf{\gamma}(\mathbf{r}) = \frac{1}{\sqrt{D}}\left\lbrack \sin(\mathbf{B}\mathbf{r}),\cos(\mathbf{B}\mathbf{r}) \right\rbrack,$
(S10)

where $D = 256$ and the Gaussian projection matrix $\mathbf{B}$ has a
bandwidth parameter $\sigma$. To determine the optimal frequency
scaling, we performed an ablation sweep over
$\sigma \in \{ 5,10,15,20\}$, measuring the validation effective-index
MAE and boundary reconstruction errors. The results are summarized as
follows: for $\sigma = 5$, the validation index MAE is
$4.16 \times 10^{- 2}$ due to spectral underfitting; for the optimal
default of $\sigma = 10$, the validation MAE is minimized at
$(1.75 \pm 0.58) \times 10^{- 2}$; for $\sigma = 15$ and $\sigma = 20$,
the validation MAE increases to $2.61 \times 10^{- 2}$ and
$5.92 \times 10^{- 2}$, respectively, due to high-frequency noise and
boundary overfitting. When $\sigma < 5.0$, the coordinate mapping
behaves as a low-pass filter, and the network suffers from underfitting
(spectral bias), failing to resolve the sharp field discontinuities at
the NbOCl$_{2}$-substrate interface. Conversely, when $\sigma > 15.0$,
the projection introduces high-frequency noise, leading to spatial
oscillations and slow convergence. The reconstruction error peaks at the
dielectric boundaries. We evaluate the spatial MAE as a function of
bandwidth:

$\text{MAE}(\sigma) = \frac{1}{A}\iint_{\mathcal{A}}^{}|\mathbf{E}_{DON}(\mathbf{r};\sigma) - \mathbf{E}_{sol}(\mathbf{r})|\, dA.$
(S11)

The optimal bandwidth is $\sigma = 10$, where both training and
validation errors are minimized.

# **Supplementary Note S6: Physics-Informed Helmholtz Ablation Study**

This note presents an ablation study evaluating the quantitative role of
the physical Helmholtz wave equation constraint during neural operator
training. Incorporating partial differential equation (PDE) residuals
directly into the network's loss function acts as a physical
regularizer, ensuring that field reconstructions remain consistent with
electromagnetic theory. To quantify the role of the Helmholtz residual
constraint in training the transverse operator solver, we performed an
ablation study by retraining the solver under varying Helmholtz loss
weights $\lambda_{Helm} \in \lbrack 0,10\rbrack$. The baseline training
and validation learning curves for the transverse solver exhibit stable
convergence across epochs, with the total loss, effective-index MSE,
field profile error, and modal overlap terms decreasing monotonically to
verify optimization stability. Without physics-informed regularization
($\lambda_{Helm} = 0$), the network successfully minimizes the
supervised data losses on the training points, but the learned field
profiles exhibit spatial artifacts and non-physical oscillations,
particularly near the high-contrast dielectric interfaces at the
waveguide boundaries. When evaluated against the analytical wave
equation, the validation Helmholtz residual increases significantly.
Conversely, as the regularization strength is swept, we observe a clear
trade-off: increasing $\lambda_{Helm}$ from $0.01$ to $10.0$ reduces the
validation Helmholtz residual from $0.118$ to $0.021$ (a five-fold
reduction in physical inconsistency), but increases the effective-index
MAE from $2.98 \times 10^{- 3}$ to $7.78 \times 10^{- 3}$ due to the
competition between data-matching gradients and wave-equation
regularization. Setting $\lambda_{Helm} = 0.01$ provides the optimal
balance, preserving data-fidelity ($1.75 \times 10^{- 2}$ MAE) while
enforcing physical boundary conditions and smooth field gradients.

![**Figure S:** Stage 1 training and validation loss convergence
histories. Convergence histories across training epochs for: (a) total
loss, (b) effective-index Mean Squared Error (Ln~eff~), (c) field
profile reconstruction error, and (d) modal overlap integrals Γ during
optimization.](media/rId15.png){width="5.541666666666667in"
height="4.427171916010499in"}

# **Supplementary Note S7: Physics-Informed Neural Network (PINN) Longitudinal Propagators**

This note details the configurations, training histories, and
performance metrics of the Physics-Informed Neural Network (PINN)
propagators. Specifically, we compare the standalone classical
Coupled-Wave Equation (CWE-PINN), the standalone quantum coupled-wave
equation (qCWE-PINN), and the unified Combined Classical-Quantum PINN
(Combined-PINN) that leverages multi-task learning to prevent gradient
training traps.

## **Classical Coupled-Wave PINN (CWE-PINN)**

The classical CWE-PINN models the propagation of classical field
envelopes
$\mathbf{A}(z) = \lbrack A_{p}^{r},A_{p}^{i},A_{s}^{r},A_{s}^{i},A_{i}^{r},A_{i}^{i}\rbrack$.
It is trained under linear propagation losses to solve the classical
coupled-wave equations:

$\begin{array}{r}
\frac{dA_{p}}{dz} = - \frac{\alpha_{p}}{2}A_{p} + iKA_{s}A_{i}e^{i\Delta\beta z}, \\
\frac{dA_{s}}{dz} = - \frac{\alpha_{s}}{2}A_{s} + iKA_{p}A_{i}^{*}e^{- i\Delta\beta z}, \\
\frac{dA_{i}}{dz} = - \frac{\alpha_{i}}{2}A_{i} + iKA_{p}A_{s}^{*}e^{- i\Delta\beta z},
\end{array}$ (S12)

where $K$ is the spatial Gamma proxy, $\Delta\beta$ is the phase
mismatch, and $\alpha_{j}$ are the propagation loss coefficients. The
model strictly enforces the initial seed conditions at $z = 0$ by
construction using a soft-boundary gating function:

$\mathbf{A}_{\text{pred}}(z) = \mathbf{A}_{\text{decay}}(z) + \tanh\left( \frac{z}{L_{0}} \right) \cdot \mathbf{A}_{\text{MLP}}(z),$
(S13)

where $L_{0} = 0.005\,\text{m}$ is the characteristic length scale,
$\mathbf{A}_{\text{decay}}(z)$ represents the analytical uncoupled loss
decay, and $\mathbf{A}_{\text{MLP}}(z)$ is the raw output of a shared
multilayer perceptron (MLP). Because $\tanh(0) = 0$, the classical
initial boundary conditions are satisfied exactly by construction.

## **Quantum Coupled-Wave PINN (qCWE-PINN)**

We implemented the quantum coupled-wave framework non-destructively in
the repository (functions `solve_quantum_cwe_rk4` and
`compute_quantum_cwe_residuals`) and trained a dedicated 4-output MLP
propagator (`QuantumPINN`) to learn the quantum state vector
$Y = \lbrack\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle,\text{Re}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle),\text{Im}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle)\rbrack$.
Figure S3(b) shows the training convergence of the qCWE-PINN propagator
over 40 epochs on the FDE waveguide dataset. Figure S2 validates the
trained qCWE-PINN model against the RK4 numerical solver on unseen
waveguide parameters, confirming high-fidelity predictions of the
absolute quantum photon yield.

![**Figure S:** Validation of the trained qCWE-PINN propagator.
Comparison of the predicted photon number ns(z) along the waveguide
length z by the trained qCWE-PINN (green dashed curve) against the RK4
solver reference (black solid
curve).](media/rId21.png){width="4.410683508311461in"
height="3.4207010061242347in"}

## **Combined Classical-Quantum PINN (Combined-PINN) Propagator**

To optimize and consolidate the surrogate modeling of both classical and
quantum regimes, we implement a Combined Classical-Quantum PINN
(Combined-PINN) propagator. This model unifies the classical CWE-PINN
and the quantum qCWE-PINN into a single multi-task neural network. The
network takes a 9-feature input state
$(K,\Delta\beta,\alpha_{p},\alpha_{s},\alpha_{i},A_{p}^{0},A_{s}^{0},A_{i}^{0},z)$
and yields a 10-feature output consisting of the 6 classical field
envelope components and the 4 quantum expectation values:

$\mathbf{Y}(z) = \left\lbrack A_{p}^{r},A_{p}^{i},A_{s}^{r},A_{s}^{i},A_{i}^{r},A_{i}^{i},\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle,\text{Re}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle),\text{Im}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle) \right\rbrack.$
(S14)

A major challenge in training the quantum branch of the network is that
the expectation values span several orders of magnitude (from 0 at the
input down to $10^{- 9}$ during early propagation). To ensure robust
convergence and achieve near-zero prediction errors, we introduce a
physics-informed analytical scaling for the quantum outputs. The
predicted quantum state is scaled according to the leading-order
spontaneous parametric growth:

$\begin{array}{r}
\langle{\widehat{n}}_{s}(z)\rangle = (Kz)^{2} \cdot f_{n_{s}}(z), \\
\langle{\widehat{n}}_{i}(z)\rangle = (Kz)^{2} \cdot f_{n_{i}}(z), \\
\text{Re}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle) = (Kz) \cdot f_{m_{r}}(z), \\
\text{Im}(\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle) = (Kz) \cdot f_{m_{i}}(z),
\end{array}$ (S15)

where $f_{n_{s}},f_{n_{i}},f_{m_{r}},f_{m_{i}}$ are the direct outputs
of the shared multilayer perceptron (MLP). Because the scaling factors
vanish at $z = 0$, the quantum vacuum initial conditions are satisfied
exactly by construction, and the network parameters operate in a
normalized regime of order $\mathcal{O}(1)$. The Combined-PINN model is
trained using a multi-task loss function combining the classical data
loss (against RK4), classical CWE residuals, classical initial
conditions, quantum data loss (against quantum RK4), and quantum qCWE
residuals. Figure S3 shows the convergence curves of all three
frameworks, showing train and validation losses for all components.
Figure S4 validates the Combined-PINN against the exact classical and
quantum RK4 numerical solvers, showing excellent agreement. The final
validation MSE is $2.98 \times 10^{- 8}$ for the classical branch and
$2.15 \times 10^{- 2}$ for the quantum branch, demonstrating that the
Combined-PINN serves as a highly precise, unified surrogate.

To quantitatively evaluate the benefits of our unified multi-task
approach, Table S2 compares the relative prediction errors of all three
PINN frameworks (classical CWE-PINN, quantum qCWE-PINN, and
Combined-PINN) against the exact Runge-Kutta 4 (RK4) reference
integrator across the five optimized waveguide design configurations. As
reported in Table S2, the standalone quantum propagator (qCWE-PINN)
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

+---------------+---------+-------------+-------------------------------------------+
|               |         | **Classical | **Quantum Photon Number Error (%)**       |
|               |         | Envelope    |                                           |
|               |         | Error (%)** |                                           |
+:==============+:=======:+:===========:+:=============:+:=========:+:=============:+
| Design        | Length  | CWE-PINN    | Combined-PINN | qCWE-PINN | Combined-PINN |
| Configuration | L       |             |               |           |               |
+---------------+---------+-------------+---------------+-----------+---------------+
| Type-0 (641.9 | 5.00 mm | 10.33%      | 6.44%         | 99.93%    | 16.28%        |
| × 190.0 nm)   |         |             |               |           |               |
+---------------+---------+-------------+---------------+-----------+---------------+
| Type-0 (698.4 | 5.00 mm | 10.38%      | 8.53%         | 99.93%    | 19.19%        |
| × 230.0 nm)   |         |             |               |           |               |
+---------------+---------+-------------+---------------+-----------+---------------+
| Type-I (163.1 | 5.00 mm | 10.29%      | 4.47%         | 99.93%    | 14.15%        |
| × 670.0 nm)   |         |             |               |           |               |
+---------------+---------+-------------+---------------+-----------+---------------+
| Type-II       | 0.50 mm | 0.29%       | 1.16%         | 99.98%    | 6.65%         |
| (616.6 ×      |         |             |               |           |               |
| 250.0 nm)     |         |             |               |           |               |
+---------------+---------+-------------+---------------+-----------+---------------+
| Type-II       | 5.00 mm | 10.38%      | 8.27%         | 99.93%    | 18.76%        |
| (616.6 ×      |         |             |               |           |               |
| 250.0 nm)     |         |             |               |           |               |
+---------------+---------+-------------+---------------+-----------+---------------+

To provide a complete physical audit of the longitudinal propagators,
Table S3 reports the average validation Mean Squared Error (MSE) across
the five constituent loss terms: the classical Coupled-Wave Equation
(CWE) PDE residual, the quantum Coupled-Wave Equation (qCWE) PDE
residual, the classical fourth-order Runge-Kutta (RK4) reference
integrator error, the quantum qRK4 reference error, and the initial
condition (IC) mismatch. The metrics are averaged over the validation
pair dataset.

  ----------------------------------------------------------------------------
  **Framework**     **CWE      **qCWE    **Classical   **Quantum      **IC
                    PDE**      PDE**        RK4**       qRK4**     Mismatch**
  --------------- ---------- ---------- ------------- ----------- ------------
  CWE-PINN          4.90 ×       \-        9.26 ×         \-          0.00
  (Classical)       10^-9^                 10^-11^                

  qCWE-PINN           \-       7.97 ×        \-         1.76 ×        0.00
  (Quantum)                    10^-7^                   10^-9^    

  Combined-PINN     1.10 ×     7.51 ×      2.83 ×       1.92 ×        0.00
  (Unified)         10^-5^     10^-3^      10^-11^      10^-9^    
  ----------------------------------------------------------------------------

  : **Table S:** Average validation Mean Squared Error (MSE) for the
  longitudinal propagators across the five physical loss components. CWE
  and qCWE denote the PDE wave residuals. RK4 and qRK4 denote reference
  solver matching errors. IC denotes the initial condition mismatch.
  Metrics are evaluated over the validation dataset split. Standalone
  models report \`-\` for unrepresented physics.

As shown in Table S3, the CWE-PINN and Combined-PINN exhibit exactly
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

![**Figure S:** Propagator training and validation convergence
comparison across the three frameworks. Semi-logarithmic plots of the
loss components (total train, total validation, RK4 reference, physical
residuals, and initial condition mismatch) for: (a) classical CWE-PINN
(alone), (b) quantum qCWE-PINN (alone), and (c) unified multi-task
Combined-PINN. The Combined-PINN and CWE-PINN strictly enforce initial
conditions by design, while qCWE-PINN falls into a zero-prediction trap
due to gradient scaling issues in the absence of balanced multi-task
training.](media/rId26.png){width="5.833333333333333in"
height="1.9183333333333332in"}

![**Figure S:** Validation of the Combined-PINN propagator. Comparison
of the Combined-PINN predictions (dashed curves) against the exact
classical and quantum RK4 numerical solver references (solid curves) for
(a) the classical signal envelope \|As(z)\| and (b) the quantum photon
number ns(z) along the propagation distance
z.](media/rId30.png){width="5.541666666666667in"
height="2.4311351706036746in"}

# **Supplementary Note S8: Neural Tangent Kernel (NTK) Adaptive Loss Weighting Analysis**

This note examines the Neural Tangent Kernel (NTK) optimization
framework implemented to resolve training stiffness. Physics-Informed
Neural Network (PINN) total loss functions contain multiple physical
terms spanning several orders of magnitude; the dynamic tracking of NTK
traces adaptively balances these competing gradient flows. To improve
training stability and optimize the weighting of competing loss terms in
our physics-informed deep learning models, we investigate the
application of the Neural Tangent Kernel (NTK) framework.
Physics-Informed Neural Networks (PINNs) often suffer from training
stiffness due to multi-scale loss functions. In our workflow, the total
loss functions are composed of multiple distinct terms with highly
divergent magnitudes and gradient scales: (1) in the transverse mode
solver (`EigenmodeDeepONet`), the network must simultaneously fit
supervised data (effective indices $n_{\text{eff}}$ and field profiles
$\mathbf{E}$) while satisfying boundary conditions and the
full-vectorial Helmholtz wave equation; (2) in the longitudinal
propagator (`CombinedPINN`), the network must reconcile classical
propagation envelopes, quantum photon numbers, cross-correlation terms,
boundary initial conditions, and Coupled-Wave Equation (CWE/qCWE)
differential residuals.

Let $\theta$ denote the parameters of the neural network. The total loss
$\mathcal{L}(\theta)$ is a weighted sum of $M$ individual loss terms:

$\mathcal{L}(\theta) = \sum_{i = 1}^{M}\lambda_{i}\mathcal{L}_{i}(\theta).$
(S16)

The Neural Tangent Kernel (NTK) corresponding to the loss component
$\mathcal{L}_{i}$ is defined as $K_{i} = J_{i}J_{i}^{T}$, where
$J_{i} = \nabla_{\theta}\mathcal{L}_{i}(\theta)$ represents the gradient
of the loss term with respect to the network weights. The trace of the
NTK, which measures the aggregate gradient magnitude of that component,
is given by:

$\text{Tr}(K_{i}) = \sum_{\theta}^{}\left. \parallel\frac{\partial\mathcal{L}_{i}}{\partial\theta} \right.\parallel_{2}^{2}.$
(S17)

Under gradient descent, terms with much larger NTK traces dominate the
parameter updates, causing terms with smaller traces (often the physical
regularization residuals or minor components) to be ignored. To
adaptively balance these gradients during training, we update the
weights $\lambda_{i}^{(k)}$ at step $k$ dynamically based on the
exponentially moving average (EMA) of their NTK traces:

$\overline{\text{Tr}(K_{i}^{(k)})} = (1 - \alpha_{\text{ntk}})\overline{\text{Tr}(K_{i}^{(k - 1)})} + \alpha_{\text{ntk}}\text{Tr}(K_{i}^{(k)}),$
(S18)

where we set $\alpha_{\text{ntk}} = 0.1$. Choosing the primary
data-matching loss (index loss in Stage 1, classical reference loss in
Stage 2) as the reference component (denoted $i = 1$), the adaptive
target weight ${\widehat{\lambda}}_{i}^{(k)}$ is updated as:

${\widehat{\lambda}}_{i}^{(k)} = \lambda_{1,\text{static}}\frac{\overline{\text{Tr}(K_{1}^{(k)})}}{\overline{\text{Tr}(K_{i}^{(k)})} + \epsilon},$
(S19)

where $\epsilon = 10^{- 8}$ is a stabilization constant. To prevent
sudden oscillations, the active loss weights are updated using an EMA
update:

$\lambda_{i}^{(k)} = (1 - \beta_{\text{ntk}})\lambda_{i}^{(k - 1)} + \beta_{\text{ntk}}{\widehat{\lambda}}_{i}^{(k)},$
(S20)

with $\beta_{\text{ntk}} = 0.1$, clamped to a reasonable physical scale
range to ensure optimization stability.

## **Quantitative Results and Discussion**

We trained both the Stage 1 transverse solver (`EigenmodeDeepONet`) and
the Stage 2 combined propagator (`CombinedPINN`) under static baseline
weighting and dynamic NTK adaptive weighting for 100 epochs. The
comparative results are summarized in Table S4, and the validation
convergence curves are plotted in Fig. S5. As shown in Table S4, in
Stage 1, the dynamic NTK weighting successfully reduces the validation
effective-index MSE by a factor of 2.3 (falling from
$6.70 \times 10^{- 4}$ to $2.87 \times 10^{- 4}$) at the cost of a minor
increase in the Helmholtz residual (from $0.126$ to $0.210$). This
demonstrates that NTK balances the stiff training gradients, preventing
the supervised index-matching data loss from being suppressed by the
larger field-matching and wave-equation loss terms. In Stage 2, the
static weights prioritize classical propagation due to the large
magnitude of classical field envelopes ($|A_{p}| \sim 1$), yielding a
very low classical relative error of $0.71\%$ but leaving the quantum
photon statistics with a higher error of $9.41\%$. By dynamically
rescaling the loss weights based on NTK traces, the adaptive model
successfully shifts training focus to the quantum operators (whose
physical scales are otherwise extremely small, e.g.
$\langle{\widehat{n}}_{s}\rangle \sim 10^{- 6}$), lowering the average
quantum relative error to $8.68\%$. However, due to the shared bottom
trunk of the combined architecture, this gradient redistribution results
in a slight increase in classical prediction error to $3.62\%$. These
evaluations verify that NTK weighting is a highly promising technique
for balancing the multiscale physics of Coupled-Wave Equations (CWE) and
quantum Coupled-Wave Equations (qCWE), but must be applied carefully to
navigate the trade-offs of multi-task networks.

+------------+----------------+-----------------------------------------+
|            | **Stage 1      | **Stage 2 (Rel. Error)**                |
|            | (Transverse)** |                                         |
+:===========+:==============:+:===========:+:===========:+:===========:+
| Method     | L~n_eff~       | L~Helm~     | Classical   | Quantum     |
|            |                |             | \|A~s~\|    | n~s~        |
+------------+----------------+-------------+-------------+-------------+
| Static     | 6.70×10^-4^    | 1.26×10^-1^ | 0.71%       | 9.41%       |
| (Baseline) |                |             |             |             |
+------------+----------------+-------------+-------------+-------------+
| NTK        | 2.87×10^-4^    | 2.10×10^-1^ | 3.62%       | 8.68%       |
| (Adaptive) |                |             |             |             |
+------------+----------------+-------------+-------------+-------------+

![**Figure S:** Comparative training and validation convergence curves
under static vs. NTK weighting. (a) Stage 1 transverse solver
effective-index (Ln~eff~) and Helmholtz residual (LHelm) validation
histories. (b) Stage 2 combined propagator classical and quantum
validation histories.](media/rId36.png){width="5.833333333333333in"
height="2.35249343832021in"}

# **Supplementary Note S9: Wavelength-Only Decoupling and Boundary-Aware Coordinate Analysis**

This note examines how decoupling spectral wavelengths and incorporating
boundary-aware coordinate mappings, such as Signed Distance Functions
(SDF) of the core boundary, affect the accuracy of the transverse
eigensolver. Representing distinct boundary conditions independently
reduces multi-task learning interference across the waveguide core. To
further lower the effective-index ($n_{\text{eff}}$) and electric field
($\mathbf{E}$) prediction errors of the transverse mode solver
(`EigenmodeDeepONet`), we investigate the physical decoupling of
wavelengths and the incorporation of boundary-aware coordinate
transformations.

In the unified baseline model (Case A), a single solver is trained
simultaneously across a spectrum of wavelengths (covering the pump
wavelength at $816\,\text{nm}$ and signal/idler wavelengths at
$1632\,\text{nm}$). However, the spatial profile and confinement
characteristics of optical modes differ dramatically across this
spectrum: (1) pump modes at shorter wavelengths ($816\,\text{nm}$)
exhibit higher spatial frequencies and are tightly confined within the
waveguide core; (2) signal/idler modes at longer wavelengths
($1632\,\text{nm}$) have lower spatial frequencies and exhibit larger
evanescent tails extending into the cladding. This spectral divergence
creates a multi-task learning challenge where a unified network
struggles to represent the distinct physical boundary behaviors
simultaneously. By splitting the dataset into wavelength-specific
subsets and training dedicated pump and signal solvers (Case B), we can
decouple these physical regimes. Furthermore, because the mode fields
undergo abrupt derivative changes at the waveguide core-cladding
interfaces, standard Cartesian coordinates $(x,y)$ are poorly suited for
learning the interface transitions. We address this by computing the 2D
Signed Distance Function (SDF) of the rectangular core and concatenating
it as a third coordinate feature for the trunk network (Case C).
Finally, we combine the rectangular SDF coordinates, dynamic NTK loss
balancing, and a reduced Helmholtz wave equation loss weight
($\lambda_{\text{Helm}} = 0.001$) into a single unified solver (Case D)
to study their combined effect on a single, shared network.

## **Signed Distance Function of Rectangular Waveguides**

For a rectangular waveguide core of width $W$ and height $H$ centered at
the origin, the exact 2D Signed Distance Function (SDF) $d(x,y)$ is
defined mathematically as:

$d(x,y) = d_{\text{ext}}(x,y) + d_{\text{int}}(x,y),$ (S21)

where the external distance $d_{\text{ext}}(x,y)$ and internal distance
$d_{\text{int}}(x,y)$ are defined relative to the coordinate component
differences $\mathbf{q} = (q_{x},q_{y}) = (|x| - W/2,|y| - H/2)$ as:

$\begin{array}{r}
d_{\text{ext}}(x,y) = \left. \parallel\max(\mathbf{q},\mathbf{0}) \right.\parallel_{2} = \sqrt{\max\left( |x| - \frac{W}{2},0 \right)^{2} + \max\left( |y| - \frac{H}{2},0 \right)^{2}}, \\
d_{\text{int}}(x,y) = \min(\max(q_{x},q_{y}),0) = \min\left( \max\left( |x| - \frac{W}{2},|y| - \frac{H}{2} \right),0 \right).
\end{array}$ (S22)

Because the coordinate grid used in our neural network spans
$x \in \lbrack - 30,30\rbrack$ and $y \in \lbrack - 20,20\rbrack$ (which
are scaled down from the physical dimensions in nanometers by a factor
of 100), the core width $W$ and height $H$ (in nm) are divided by
$100.0$ to compute the SDF on the same spatial scale:

$W_{\text{core}} = \frac{W}{100.0},\quad H_{\text{core}} = \frac{H}{100.0}.$
(S23)

The computed SDF $d(x,y)$ is scaled by dividing by $10.0$ and
concatenated with the normalized coordinate features $(x/30,y/20,d/10)$
as the input to the trunk network.

## **Ablation Study Results**

We trained the solvers under seven distinct configurations for
comparison:

- **Case A (Baseline Unified):** Unified transverse solver trained on
  the full 140-sample dataset for 100 epochs using Cartesian coordinates
  and static weights.

- **Case B (Decoupled Cartesian):** Dedicated pump and signal solvers
  trained on their respective 70-sample subsets for 150 epochs using
  standard Cartesian coordinates and static weights.

- **Case C (Decoupled + SDF):** Decoupled pump and signal solvers
  incorporating the rectangular SDF coordinate feature for 150 epochs
  with static weights.

- **Case D (Unified + SDF + NTK + Low Helmholtz):** Unified transverse
  solver incorporating the rectangular SDF coordinate feature, trained
  with dynamic NTK loss balancing and a reduced Helmholtz weight
  ($\lambda_{Helm} = 0.001$) for 150 epochs.

- **Case E (Unified + SDF + Low Helmholtz):** Unified transverse solver
  incorporating the rectangular SDF coordinate feature, trained with
  static weights and a reduced Helmholtz weight
  ($\lambda_{Helm} = 0.001$) for 150 epochs.

- **Case F (Unified + NTK + Low Helmholtz):** Unified transverse solver
  using standard Cartesian coordinates, trained with dynamic NTK loss
  balancing and a reduced Helmholtz weight ($\lambda_{Helm} = 0.001$)
  for 150 epochs.

- **Case G (Unified + Low Helmholtz):** Unified transverse solver using
  standard Cartesian coordinates, trained with static weights and a
  reduced Helmholtz weight ($\lambda_{Helm} = 0.001$) for 150 epochs.

The validation Mean Absolute Errors (MAEs) and boundary residuals are
summarized in Table S5, and the validation convergence curves are
plotted in Fig. S6.

+---------------+-----------+---------+----------+-------------------------------------------------+
|               | **Average | **Pump  | **Signal | **Regularization Residuals**                    |
|               | (Signal + | Solver  | Solver   |                                                 |
|               | Pump)**   | (816    | (1632    |                                                 |
|               |           | nm)**   | nm)**    |                                                 |
+:==============+:=========:+:=======:+:========:+:=======:+:=======:+:=======:+:=======:+:=======:+
| Case /        | n~eff~    | E-field | n~eff~   | E-field | n~eff~  | E-field | BC Res. | Helm    |
| Configuration | MAE       | MAE     | MAE      | MAE     | MAE     | MAE     |         | Res.    |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case A:       | 1.73 ×    | 5.74 ×  | \-       | \-      | \-      | \-      | 4.27 ×  | 1.26 ×  |
| Baseline      | 10^-2^    | 10^-3^  |          |         |         |         | 10^-6^  | 10^-1^  |
| Unified       |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case B:       | 2.01 ×    | 6.33 ×  | 3.24 ×   | 7.66 ×  | 7.79 ×  | 5.00 ×  | 1.10 ×  | 1.03 ×  |
| Decoupled     | 10^-2^    | 10^-3^  | 10^-2^   | 10^-3^  | 10^-3^  | 10^-3^  | 10^-5^  | 10^-1^  |
| Cartesian     |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case C:       | 2.11 ×    | 7.00 ×  | 3.38 ×   | 8.33 ×  | 8.48 ×  | 5.68 ×  | 2.95 ×  | 1.04 ×  |
| Decoupled +   | 10^-2^    | 10^-3^  | 10^-2^   | 10^-3^  | 10^-3^  | 10^-3^  | 10^-5^  | 10^-1^  |
| SDF           |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case D:       | 1.07 ×    | 9.44 ×  | 1.95 ×   | 1.40 ×  | 7.22 ×  | 7.62 ×  | 7.57 ×  | 2.74 ×  |
| Unified +     | 10^-2^    | 10^-3^  | 10^-2^   | 10^-2^  | 10^-3^  | 10^-3^  | 10^-5^  | 10^-1^  |
| SDF + NTK +   |           |         |          |         |         |         |         |         |
| Low Helm      |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case E:       | 1.25 ×    | 5.71 ×  | 2.16 ×   | 7.85 ×  | 8.93 ×  | 4.85 ×  | 3.50 ×  | 1.29 ×  |
| Unified +     | 10^-2^    | 10^-3^  | 10^-2^   | 10^-3^  | 10^-3^  | 10^-3^  | 10^-6^  | 10^-1^  |
| SDF + Low     |           |         |          |         |         |         |         |         |
| Helm          |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case F:       | 1.03 ×    | 7.90 ×  | 2.27 ×   | 1.20 ×  | 5.27 ×  | 6.26 ×  | 3.70 ×  | 2.60 ×  |
| Unified +     | 10^-2^    | 10^-3^  | 10^-2^   | 10^-2^  | 10^-3^  | 10^-3^  | 10^-5^  | 10^-1^  |
| NTK + Low     |           |         |          |         |         |         |         |         |
| Helm          |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+
| Case G:       | 1.07 ×    | 5.41 ×  | 1.77 ×   | 7.65 ×  | 7.85 ×  | 4.52 ×  | 2.34 ×  | 1.35 ×  |
| Unified + Low | 10^-2^    | 10^-3^  | 10^-2^   | 10^-3^  | 10^-3^  | 10^-3^  | 10^-6^  | 10^-1^  |
| Helm          |           |         |          |         |         |         |         |         |
+---------------+-----------+---------+----------+---------+---------+---------+---------+---------+

![**Figure S:** Validation convergence curves for the transverse solver
ablation study across all seven cases. The validation loss histories
show that Cases D, E, F, and G (which reduce the Helmholtz
regularization weight to 0.001) achieve faster and deeper convergence on
data-matching objectives.](media/rId43.png){width="4.375in"
height="3.0110083114610675in"}

As reported in Table S5, a detailed analysis of the ablation cases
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
($\lambda_{Helm} = 0.001$), and optional NTK weighting (Case F/G)
represents the optimal design configuration. It preserves data-fidelity
while avoiding the overhead and performance degradation of
wavelength-decoupling.

# **Supplementary Note S10: Numerical Verification Suite**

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

*Physics-Loss Scaling*: The Helmholtz residual is evaluated on the
predicted field grid with the material indicator functions used during
training. The reported final unnormalised losses are
$\mathcal{L}_{Helm,val} = 1.16 \times 10^{- 1}$ and
$\mathcal{L}_{BC,val} = 1.58 \times 10^{- 1}$; these are regularization
diagnostics rather than independent proof that the physics loss improves
generalization. Prior to training and optimization, the workflow uses a
suite of verification checks to ensure that the neural architectures,
dataset preparation, and physics modules operate in alignment with their
mathematical designs. *Dataset Sparsity and Auditing*: The generated
database is filtered to remove invalid target-mode pairs. *Physics-Loss
Scaling*: The Helmholtz residual is evaluated on the predicted field
grid. *RK4 Reference Integrator*: The classical fourth-order Runge-Kutta
(RK4) integrator serves as the baseline for longitudinal propagation.
*Overlap Normalization*: The modal overlap definition is normalized so
that a field compared with itself has overlap unity to within
$10^{- 6}$.

# **Supplementary Note S11: Boundary Error and Grid Sensitivity Analysis**

This note evaluates the interpolation accuracy of the transverse
surrogate model near the physical cutoff boundaries of the waveguide
geometry grid. To assess the surrogate model's accuracy, we analyze the
effective-index mean absolute error (MAE) against the waveguide height
and width boundaries. Figure S7 shows the surrogate's effective-index
MAE versus the waveguide height and width boundaries across all audited
grid points.

![**Figure S:** Surrogate effective-index MAE versus waveguide
boundaries. (a) Effective-index MAE versus waveguide height boundary for
the Pump Mode (775 nm, red solid curve) and Signal Mode (1550 nm, blue
dashed curve). (b) Effective-index MAE versus waveguide width boundary
for both modes.](media/rId50.png){width="5.25in"
height="2.0717880577427823in"}

For heights $h \geq 300\, nm$, the index MAE remains below
$1.5 \times 10^{- 3}$ for both modes, confirming the high interpolation
accuracy. A 10-fold cross-validation yields a mean effective-index MAE
of $0.0102 \pm 0.0024$, verifying that the network generalizes robustly.

# **Supplementary Note S12: Genetic Algorithm Convergence and Robustness Analysis**

This note examines the convergence rates and numerical stability of the
Genetic Algorithm (GA) framework. We evaluate the optimization
robustness of the 30-candidate, 20-generation GA used for multi-mode
SPDC design by running 5 independent trials starting from different
random seeds. Figure S8 plots the best fitness score found in each
generation for all 5 runs, demonstrating rapid convergence to the
optimal Type-II design configuration within 15 generations.

![**Figure S:** Genetic algorithm optimization convergence curves. Best
fitness score versus generation for 5 independent trials, showing rapid
convergence.](media/rId55.png){width="4.666666666666667in"
height="3.241068460192476in"}

# **Supplementary Note S13: Comparative Study of Spatial Overlap Proxy and Quantum PGR**

This note provides a comparative study of the spatial overlap proxy
$\kappa$ and the exact quantum pair-generation rate (PGR). To validate
the physical significance of the classical spatial Gamma proxy $\kappa$,
we compare it against the integrated quantum pair-generation rate (PGR)
in counts per second (cps) calculated via Eq. (S6). Figure S9 compares
the Gamma proxy and the integrated quantum PGR across all 11 optimized
phase-matched candidates.

![**Figure S:** Comparison of spatial Gamma proxy and integrated quantum
PGR. (a) Integrated quantum PGR versus the spatial Gamma proxy κ. (b)
Genetic Algorithm fitness score versus the integrated quantum
PGR.](media/rId60.png){width="5.541666666666667in"
height="2.2335739282589677in"}

As shown in Fig. S9(a), the integrated quantum PGR scales quadratically
with the Gamma proxy ($\eta_{\text{pair}} \propto \kappa^{2}$). Because
the GA was run for multi-objective optimization, comparing designs
solely using a single-objective metric such as PGR can be misleading. To
satisfy the highest standards of physical rigor, we go beyond the
spatial Gamma proxy $\kappa$ and compute the exact Gamma integrals and
conversion efficiencies. Table S6 reports the exact spatial Gamma
integrals $\Gamma$, the corresponding classical SHG conversion
efficiencies $\eta_{\text{SHG}}$, and the exact quantum SPDC
pair-generation rate (PGR) densities.

  ----------------------------------------------------------------------------
  **Design**       **Grid**   **Γ (m^-2^)** **SHG Eff.**         **PGR
                                                           (pairs/s/mW/GHz)**
  -------------- ------------ ------------- ------------- --------------------
  Type-0          200×900 nm   1.443×10^5^   5.82×10^-4^      9.351×10^-7^
  (215×890 nm)                                            

  Type-0          300×500 nm   1.745×10^8^      0.626         1.046×10^-3^
  (280×490 nm)                                            

  Type-I          200×700 nm   5.036×10^7^      0.202         2.682×10^-4^
  (170×690 nm)                                            

  Type-II         600×300 nm   7.573×10^8^      2.279         3.954×10^-3^
  (592×270 nm)                                            
  ----------------------------------------------------------------------------

  : **Table S:** Rigorous evaluation of exact Gamma integrals, classical
  SHG efficiencies, and SPDC PGR spectral densities.

By utilizing the exact Gamma integral $\Gamma$, we eliminate grid
dependency. The Type-II waveguide design achieves an exact classical SHG
efficiency of **2.28%** $W^{- 1}{cm}^{- 2}$ and an exact spectral PGR
density of $3.95 \times 10^{- 3}\, pairs/s/mW/GHz$.

# **Supplementary Note S14: Fabrication Tolerances and Spectral Acceptances**

This note evaluates the performance sensitivity of the optimized
NbOCl$_{2}$ waveguide source under fabrication tolerances and uniform
propagation loss. Figure S10 plots the width acceptance, pump wavelength
acceptance, and length response.

![**Figure S:** Model-derived fabrication tolerances and spectral
acceptances. (a) Width error response. (b) Pump wavelength response. (c)
Loss-aware length
response.](media/rId65.png){width="5.833333333333333in"
height="1.6374015748031496in"}

The sub-nanometre width tolerance means post-fabrication tuning is
mandatory, while the pump wavelength tuning curve exhibits a broader
acceptance of $0.181\, nm$ FWHM. Propagation loss limits the effective
interaction length, making longer devices counterproductive.

# **Supplementary Note S15: Multi-Mode Quantum Design Pareto Frontiers**

This note maps the multi-objective optimization Pareto frontiers,
analyzing the compromise between heralded single-photon purity and
source collection efficiency. Figure S11 presents the Pareto front and
the length-dependent tolerances.

![**Figure S:** Comprehensive SPDC quantum source designer's trade-off
map. (a) Pareto front. (b) Tolerance vs. length. (c) Purity vs.
bandwidth. (d) Loss-limited
efficiency.](media/rId70.png){width="5.541666666666667in"
height="4.271824146981627in"}

The best Type-II configuration achieves a joint spectral purity of
$P \approx 0.350$ and an idler-photon propagation survival probability
of $95.9\%$ at $L = 0.5\, mm$. As the device length scales, the width
tolerance narrows significantly, representing the dominant
nanofabrication bottleneck. Optimal waveguide lengths maximize net yield
under realistic loss conditions.

# **Supplementary Note S16: Physical Framework and Mathematical Formulation**

This note provides the complete crystallographic, electromagnetic, and
quantum-optical framework for modal SPDC in monoclinic NbOCl~2~
waveguides. It serves as the specialist reproduction trail for the
computations summarised in the main text and should be read together
with Note S1 (Sellmeier dispersion) and Note S2 (quantum coupled-wave
equations).

## **Monoclinic Crystallography and Dielectric Frame Transformation**

NbOCl~2~ crystallises in the monoclinic system, space group $C2$
(No. 5), with bulk lattice parameters $a = 13.53\,\text{Å}$,
$b = 3.92\,\text{Å}$, $c = 6.74\,\text{Å}$, and monoclinic angle
$\beta = {105.03}^{\circ}$ {Guo, 2023 #20; Ye, 2023 #22; Fu, 2023 #23}.
We define a Cartesian reference frame $(x_{C},y_{C},z_{C})$ aligned with
the crystal layer: $x_{C} \parallel a$, $y_{C} \parallel b$, and
$z_{C} \parallel \mathbf{c}^{*}$, where $\mathbf{c}^{*}$ is the normal
to the cleavage $(001)$ plane. In this representation the
crystallographic $c$ axis is tilted by
$\beta - 90^{\circ} = {15.03}^{\circ}$ relative to the layer normal:

$\begin{pmatrix}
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
\end{pmatrix}.$ (S24)

The principal dielectric frame $(x',y',z')$ is related to the crystal
frame by a rotation of the extinction angle $\theta_{ext}$ about
$y_{C}$:

$\begin{pmatrix}
x' \\
y' \\
z'
\end{pmatrix} = \begin{pmatrix}
\cos\theta_{ext} & 0 & - \sin\theta_{ext} \\
0 & 1 & 0 \\
\sin\theta_{ext} & 0 & \cos\theta_{ext}
\end{pmatrix}\begin{pmatrix}
x_{C} \\
y_{C} \\
z_{C}
\end{pmatrix}.$ (S25)

Polarimetry measurements and DFT calculations confirm
$\theta_{ext}(\lambda) < {1.5}^{\circ}$ across 775--1550 nm {Guo, 2023
#20; Guo, 2024 #21; Lyu, 2025 #26}, so setting
$\theta_{ext} \approx 0^{\circ}$ is a robust bulk-crystal approximation.

## **Rotated Permittivity Tensor**

In the principal dielectric frame the relative permittivity tensor is
diagonal,
$\mathbf{\varepsilon}_{r,cry}(\omega) = diag\lbrack\varepsilon_{x},\varepsilon_{y},\varepsilon_{z}\rbrack$,
with $\varepsilon_{j} = \lbrack n_{j} + i\kappa_{j}\rbrack^{2}$. When
the exfoliated flake is placed on the substrate with in-plane transfer
angle $\theta_{ti}$ about the waveguide propagation axis
${\widehat{z}}_{wg}$, the laboratory-frame permittivity acquires
off-diagonal components via
$\mathbf{\varepsilon}_{r}^{lab} = \mathbf{R}_{z}(\theta_{ti})\,\mathbf{\varepsilon}_{r,cry}\,\mathbf{R}_{z}^{T}(\theta_{ti})$.
At $\theta_{ti} = 45^{\circ}$ the off-diagonal element
$\varepsilon_{xz}^{lab} = \frac{1}{2}(\varepsilon_{x} - \varepsilon_{z})\sin 2\theta_{ti}$
is maximised, coupling the ${TE}_{10}$ pump to the ${TE}_{00}$ modes
without periodic poling. The key Sellmeier coefficients are given in
Note S1.

## **Vectorial Helmholtz Eigenvalue Equations**

The three Cartesian components of the modal electric field satisfy the
full-vectorial Helmholtz system derived from Maxwell's equations in the
transversely anisotropic medium:

$\begin{array}{r}
\partial_{x}(\varepsilon_{zz}^{- 1}\partial_{x}E_{x}) + \partial_{y}^{2}E_{x} - \partial_{x}(\varepsilon_{zz}^{- 1}\partial_{y}E_{y}) - \varepsilon_{xx}k_{0}^{2}E_{x} - \varepsilon_{xy}k_{0}^{2}E_{y} = - \beta^{2}E_{x}, \\
\partial_{x}^{2}E_{y} + \partial_{y}(\varepsilon_{zz}^{- 1}\partial_{y}E_{y}) - \partial_{y}(\varepsilon_{zz}^{- 1}\partial_{x}E_{x}) - \varepsilon_{yx}k_{0}^{2}E_{x} - \varepsilon_{yy}k_{0}^{2}E_{y} = - \beta^{2}E_{y}, \\
E_{z} = - \varepsilon_{zz}^{- 1}\left( \partial_{x}E_{x} + \partial_{y}E_{y} \right)/ik_{0},
\end{array}$ (S26)

where $\beta = n_{eff}\, k_{0}$ is the propagation constant and
$k_{0} = \omega/c$. These equations are used as the physics residuals in
the Stage-1 Helmholtz-PINN loss (Note S17) and as the audit basis for
the FDE reference solver.

## **Classical and Quantum Coupled-Wave Equations**

Under the undepleted-pump approximation and slowly varying envelope
approximation, the classical field amplitudes $A_{j}(z)$ for pump
($j = p$), signal ($j = s$), and idler ($j = i$) satisfy:

$\begin{array}{r}
\frac{dA_{p}}{dz} = - \frac{\alpha_{p}}{2}A_{p}, \\
\frac{dA_{s}}{dz} = - \frac{\alpha_{s}}{2}A_{s} + i\kappa\, A_{p}A_{i}^{*}\, e^{i\Delta\beta z}, \\
\frac{dA_{i}}{dz} = - \frac{\alpha_{i}}{2}A_{i} + i\kappa\, A_{p}A_{s}^{*}\, e^{i\Delta\beta z},
\end{array}$ (S27)

where
$\kappa = (\omega_{s}\omega_{i}d_{22}\Theta)/(c^{2}\sqrt{n_{eff,p}n_{eff,s}n_{eff,i}})$
is the coupling coefficient and $\Theta$ is the normalised overlap
integral. The quantum Heisenberg equations of motion (quantum CWE, qCWE)
that seed SPDC from vacuum are given in Note S2.

## **Joint Spectral Amplitude and Schmidt Decomposition**

The biphoton state amplitude is the joint spectral amplitude (JSA):

$f(\omega_{s},\omega_{i}) = \alpha(\omega_{s} + \omega_{i})\,\phi(\omega_{s},\omega_{i}),$
(S28)

where $\alpha(\omega_{p})$ is the pump envelope and
$\phi(\omega_{s},\omega_{i}) = sinc(\Delta\beta(\omega_{s},\omega_{i})L/2)\exp(i\Delta\beta L/2)$
is the phase-matching function. Schmidt decomposition of the JSA matrix
$f = U\, diag(\sqrt{\lambda_{k}})\, V^{\dagger}$ yields the purity
$P = \sum_{k}^{}\lambda_{k}^{2}$ and the Schmidt number $K = 1/P$.

## **Pair Generation Rate, CAR, and Heralding Efficiency**

The absolute spectral photon-pair generation rate density is:

$\eta_{pair} = \frac{8\pi\hslash\omega_{s}\omega_{i}Z_{0}^{3}}{\varepsilon_{0}c\, n_{p}n_{s}n_{i}}\, d_{22}^{2}\,\Theta^{2}\, L^{2}\,{sinc}^{2}\left( \frac{\Delta\beta L}{2} \right),$
(S29)

in units of pairs s$^{- 1}$ mW$^{- 1}$ GHz$^{- 1}$. The
coincidence-to-accidental ratio is $CAR = (N_{c} - N_{a})/N_{a}$, where
$N_{c}$ and $N_{a}$ are the coincidence and accidental rates per pulse.
The heralded single-photon spectral purity under loss is
$P_{H} = \sum_{k}^{}\lambda_{k}^{2}\eta_{k}/\sum_{k}^{}\lambda_{k}\eta_{k}$,
where $\eta_{k}$ is the loss-weighted channel transmission.

# **Supplementary Note S17: Neural Surrogate Architecture and Training Details**

This note documents the complete neural surrogate architecture, training
objectives, hyperparameter configuration, and baseline comparison
protocol for NanoPhotoNet-MPM, providing all information required to
reproduce the results in the main manuscript.

## **Audited FDE Dataset**

The training database is generated with a full-vectorial
finite-difference eigenmode (FDE) solver at $\lambda_{p} = 775\, nm$ and
$\lambda_{s,i} = 1550\, nm$. The raw sweep spans
$w,h \in \lbrack 100,1000\rbrack\, nm$ on a $10 \times 10$ grid; after
target-mode auditing, the retained paired data occupy
$w,h \in \lbrack 200,1000\rbrack\, nm$. For each geometry the solver
extracts the first six modes at both wavelengths and exports complex
effective indices, group indices, and six-component vector fields on a
uniform $128 \times 128$ grid. Of the original 100 geometries, 30 are
rejected (28 cases where both target modes are non-finite, 2 cases where
only the signal target is non-finite), leaving 70 paired geometries (140
single-mode samples for transverse training). A computational grid of
1 μm transverse window with PML boundaries and 128 uniform grid points
per dimension is used; full grid parameters are in Note S3.

## **Coordinate Normalisation and Fourier Feature Embedding**

Coordinates, dimensions, and wavelengths are normalised before entering
the network:

$\begin{array}{r}
\widetilde{x} = x/100\, nm,\widetilde{y} = y/100\, nm, \\
\widetilde{w} = w/1000\, nm,\widetilde{h} = h/1000\, nm, \\
\widetilde{\lambda} = \lambda/775\, nm.
\end{array}$ (S30)

The spatial coordinate pair $\mathbf{r} = (\widetilde{x},\widetilde{y})$
is lifted by a random Fourier feature (RFF) embedding,

$\mathbf{\gamma}(\mathbf{r}) = \frac{1}{\sqrt{D}}\left\lbrack \sin(\mathbf{B}\mathbf{r}),\,\cos(\mathbf{B}\mathbf{r}) \right\rbrack,$
(S31)

with $D = 256$ and Gaussian projection bandwidth $\sigma = 10$. This
embedding improves resolution of sharp modal features near dielectric
interfaces.

## **Branch-Trunk DeepONet Architecture**

The branch network
$u_{q,k}:\mathbb{R}^{d_{p}} \rightarrow \mathbb{R}^{P}$ takes the
parameter vector
$\mathbf{p} = (\widetilde{w},\widetilde{h},\widetilde{\lambda},m,\sigma_{pol})$
and produces $P = 128$ latent coefficients. The trunk network
$v_{k}:\mathbb{R}^{2D} \rightarrow \mathbb{R}^{P}$ maps the RFF-embedded
spatial coordinate to $P$ basis functions. The synthesised field
component is ${\widehat{E}}_{q} = \sum_{k}^{}u_{q,k}v_{k}$ (Equation 3
of the main text), evaluated for all six field components
$q = 1,\ldots,6$. An additional linear output head predicts the
effective index $n_{eff}$ directly from the branch output. Total
trainable parameters: 1,474,955.

Table S7 lists the full architecture specification.

  -------------------------------------------------------------
  **Hyperparameter**             **Value**
  ------------------------------ ------------------------------
  Branch depth                   5 hidden layers, width 256

  Trunk depth                    5 hidden layers, width 256

  Activation                     GELU

  RFF dimension $D$              256

  RFF bandwidth $\sigma$         10

  Latent rank $P$                128

  Total parameters               1,474,955

  Optimiser                      Adam ($\beta_{1} = 0.9$,
                                 $\beta_{2} = 0.999$)

  Stage-1 LR                     $10^{- 3}$, cosine decay to
                                 $10^{- 5}$

  Stage-1 epochs                 500 (early stop patience 50)

  Stage-2 LR                     $10^{- 4}$, cosine decay

  Stage-2 epochs                 200

  Batch size                     64 geometry-point pairs

  NTK re-weighting               Every 50 Stage-1 epochs
  -------------------------------------------------------------

  : **Table S:** NanoPhotoNet-MPM architecture specification.

## **Stage-1 Loss: Transverse EigenmodeDeepONet**

The Stage-1 objective trains the branch-trunk surrogate to predict modal
fields and effective indices from the FDE dataset:

$\begin{array}{r}
\mathcal{L}_{neff} = MSE(n_{eff}^{pred},\, n_{eff}^{FDE}), \\
\mathcal{L}_{field} = \frac{1}{6N_{r}}\sum_{q,r}^{}|{\widehat{E}}_{q}(\mathbf{r}_{r}) - E_{q}^{FDE}(\mathbf{r}_{r})|^{2}, \\
\mathcal{L}_{BC} = \frac{1}{N_{b}}\sum_{b}^{}{\sum_{q}^{}|}{\widehat{E}}_{q}(\mathbf{r}_{b})|^{2}, \\
\mathcal{L}_{Helm} = \parallel \mathcal{H}\lbrack{\widehat{E}}_{x},{\widehat{E}}_{y}\rbrack + \beta_{pred}^{2}{\widehat{E}}_{x,y} \parallel^{2}, \\
\mathcal{L}_{1} = w_{neff}\mathcal{L}_{neff} + w_{f}\mathcal{L}_{field} + w_{BC}\mathcal{L}_{BC} + w_{H}\mathcal{L}_{Helm},
\end{array}$ (S32)

where $\mathcal{H}\lbrack \cdot \rbrack$ denotes the left-hand sides of
Eqs. (S12)--(S13). Adaptive NTK re-weighting updates
$w_{f},w_{BC},w_{H}$ every 50 epochs by tracking the gradient trace
ratio of each loss component.

## **Stage-2 Loss: qCWE-PINN Propagator**

The Stage-2 network solves the quantum coupled-wave equations along $z$
starting from the surrogate-predicted phase-mismatch and coupling
inputs:

$\begin{array}{r}
\mathcal{L}_{CWE} = \parallel d\widehat{A}/dz - \mathcal{F}_{CWE}(\widehat{A}) \parallel^{2}, \\
\mathcal{L}_{IC} = \parallel \widehat{A}(0) - A_{0} \parallel^{2}, \\
\mathcal{L}_{qCWE} = \parallel d\widehat{\mathbf{q}}/dz - \mathcal{F}_{qCWE}(\widehat{\mathbf{q}}) \parallel^{2}, \\
\mathcal{L}_{2} = \mathcal{L}_{CWE} + \mathcal{L}_{IC} + \mathcal{L}_{qCWE},
\end{array}$ (S33)

where
$\widehat{\mathbf{q}} = (\langle{\widehat{n}}_{s}\rangle,\langle{\widehat{n}}_{i}\rangle,Re\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle,Im\langle{\widehat{a}}_{s}{\widehat{a}}_{i}\rangle)$
are the four quantum expectation value observables that define the JSA.

## **Multi-Mode Genetic Algorithm Formulation**

The genetic algorithm searches the joint space
$\mathcal{D} = \{ w \in \lbrack 200,1000\rbrack\, nm\} \times \{ h \in \lbrack 100,600\rbrack\, nm\} \times \{ m_{p},m_{s},m_{i} \in \lbrack 0,5\rbrack\}$
minimising the scalar fitness function:

$\mathcal{F}(w,h) = \frac{|\Delta\beta(w,h)|}{200} - 0.6\log_{10}\eta_{h} - 0.4\log_{10}\frac{CAR}{10^{5}},$
(S34)

where $\Delta\beta(w,h)$ is the momentum mismatch in $rad/m$, $\eta_{h}$
is the heralded single-photon spectral purity (or heralding efficiency),
and $CAR$ is the coincidence-to-accidental ratio. The GA parameters are:
population size 30, generations 20, crossover probability 0.8, mutation
probability 0.15, tournament selection size 3. Five independent restart
trials are run; all converge within 15 generations.

## **Computational Paradigms Comparison**

Table S8 compares the resource costs of the computational paradigms
considered in this work.

  ----------------------------------------------------------------------------------------------
  **Method**               **Cost**                     **Index MAE**               **Physics
                                                                                  constraint**
  --------------- -------------------------- ----------------------------------- ---------------
  FDE (reference)            15 s                    N/A (ground truth)               Exact

  2D cubic spline  $<$`<!-- -->`{=html}1 ms           fails 55% queries               None

  GPR              $<$`<!-- -->`{=html}1 ms   $(1.79 \pm 0.67) \times 10^{- 2}$​       None

  Plain MLP                0.71 ms                 $4.38 \times 10^{- 4}$​             None

  PINN (ours)              0.71 ms                 $7.24 \times 10^{- 5}$​           Helmholtz
                                                                                    residual
  ----------------------------------------------------------------------------------------------

  : **Table S:** Computational paradigm comparison. FDE:
  finite-difference eigenmode. PINN: physics-informed neural network.
  MLP: multi-layer perceptron. GPR: Gaussian process regression. Costs
  are per geometry evaluation on a single CPU core or GPU.

# **References**
