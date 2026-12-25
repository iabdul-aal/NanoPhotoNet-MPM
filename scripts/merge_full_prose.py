import re

def clean_paragraph(p):
    # Filter out table lines and image tags
    if p.startswith('|') or p.startswith('+') or p.startswith('!['):
        return None
    if p.startswith(':') or p.startswith('---'):
        return None
        
    # Filter out captions (which have special markers like ^*^, ~s~, or start with specific words)
    if '^*^' in p or r'^\*^' in p or '~s~' in p:
        return None
    if 'intensity envelopes' in p or 'absolute error' in p:
        if len(p) < 600:
            return None
        
    # If the paragraph is too short, skip
    if len(p.split()) < 15:
        return None
        
    # Replace the multi-line degenerate coordinates array block
    p = re.sub(r'\$\$\\begin\{array\}.*?\\end\{array\}\$\$', r'$w^* = 283.13\\,\\mathrm{nm}$ and $h^* = 500.00\\,\\mathrm{nm}$', p, flags=re.DOTALL)
        
    # Clean up Greek letter mu and units
    p = p.replace('\\text{μm}', '\\upmu\\mathrm{m}')
    p = p.replace('μm', '\\upmu\\mathrm{m}')
    p = p.replace('μ', '\\upmu{}')
    p = p.replace('\u03bc', '\\upmu{}')
        
    # Replace unit formats and variables, ensuring we don't nest math delimiters
    # Split by '$'
    parts = p.split('$')
    for idx in range(len(parts)):
        # odd indices are inside math, even indices are outside math
        in_math = (idx % 2 != 0)
        text_segment = parts[idx]
        
        # If outside math, format variables
        if not in_math:
            text_segment = text_segment.replace('w^*', '$w^*$')
            text_segment = text_segment.replace('h^*', '$h^*$')
            text_segment = text_segment.replace('g^*', '$g^*$')
            text_segment = text_segment.replace('w_{\\Delta\\beta = 0}', '$w^*$')
            text_segment = text_segment.replace('h_{\\Delta\\beta = 0}', '$h^*$')
        
        # Replace unit formats
        # We match numbers followed by nm, mm, ps, dB, rad/m, pm/V, %
        for unit in ['nm', 'mm', 'ps', 'dB', 'rad/m', 'pm/V', 'GHz', 'THz', 'V']:
            pattern = re.compile(r'(\b\d+(?:\.\d+)?)\s*(?:\\,)?\s*' + re.escape(unit) + r'\b')
            if in_math:
                text_segment = pattern.sub(r'\1\\,\\mathrm{' + unit + '}', text_segment)
            else:
                text_segment = pattern.sub(r'$\1\\,\\mathrm{' + unit + '}$', text_segment)
                
        # Handle percentage specifically
        percent_pattern = re.compile(r'(\b\d+(?:\.\d+)?)\s*(?:\\,)?\s*%')
        if in_math:
            text_segment = percent_pattern.sub(r'\1\\%', text_segment)
        else:
            text_segment = percent_pattern.sub(r'$\1\\%$', text_segment)
            
        parts[idx] = text_segment
        
    p = "$".join(parts)
    
    # Fix math styles to be upright
    p = p.replace('_p', '_\\mathrm{p}')
    p = p.replace('_s', '_\\mathrm{s}')
    p = p.replace('_i', '_\\mathrm{i}')
    p = p.replace('_g', '_\\mathrm{g}')
    p = p.replace('n_{eff,00}', 'n_{\\mathrm{eff,00}}')
    p = p.replace('n_{eff,10}', 'n_{\\mathrm{eff,10}}')
    p = p.replace('n_{eff}', 'n_{\\mathrm{eff}}')
    p = p.replace('n_{g,p}', 'n_{\\mathrm{g,p}}')
    p = p.replace('n_{g,s}', 'n_{\\mathrm{g,s}}')
    p = p.replace('n_{g,i}', 'n_{\\mathrm{g,i}}')
    p = p.replace('n_x', 'n_x')
    p = p.replace('n_y', 'n_y')
    p = p.replace('n_z', 'n_z')
    p = p.replace('W_1', 'W_1')
    p = p.replace('W_2', 'W_2')
    p = p.replace('W^*_2', 'W^*_2')
    p = p.replace('W^\\*', 'W^*')
    
    # Replace unicode symbols with LaTeX commands
    p = p.replace('\u2006', ' ') # thin space
    p = p.replace('\u0399', 'I') # Greek Iota -> I
    p = p.replace('\u0393', '\\Gamma') # Gamma
    p = p.replace('\u03bb', '\\lambda') # lambda
    p = p.replace('\u03c9', '\\omega') # omega
    p = p.replace('\u03b2', '\\beta') # beta
    p = p.replace('\u03b7', '\\eta') # eta
    p = p.replace('\u03c4', '\\tau') # tau
    p = p.replace('\u03c3', '\\sigma') # sigma
    p = p.replace('\u03b8', '\\theta') # theta
    p = p.replace('\u0394', '\\Delta') # Delta
    p = p.replace('\u2212', '-') # minus
    p = p.replace('\u2264', '\\le') # less equal
    p = p.replace('\u2265', '\\ge') # greater equal
    p = p.replace('\u00b1', '\\pm') # pm
    p = p.replace('\u00b0', '^\\circ') # degree
    p = p.replace('\u2248', '\\approx') # approx
    p = p.replace('\u2261', '\\equiv') # equiv
    p = p.replace('\u2260', '\\neq') # neq
    p = p.replace('\u00d7', '\\times') # times
    p = p.replace('\u2211', '\\sum') # sum
    p = p.replace('\u2208', '\\in') # in
    p = p.replace('\u221e', '\\infty') # infinity
    p = p.replace('\u2329', '\\langle') # langle
    p = p.replace('\u232a', '\\rangle') # rangle
    p = p.replace('\u223c', '\\sim') # sim
    p = p.replace('\u2192', '\\rightarrow') # rightarrow
    
    # Fix references
    p = p.replace('Fig. 3(b)', 'Fig.~\\ref{fig:dispersion}(b)')
    p = p.replace('Fig. 3(c)', 'Fig.~\\ref{fig:dispersion}(c)')
    p = p.replace('Fig. 4', 'Fig.~\\ref{fig:field_comparison}')
    p = p.replace('Figure 4', 'Fig.~\\ref{fig:field_comparison}')
    p = p.replace('Fig. 5', 'Fig.~\\ref{fig:spdc_metrics}')
    p = p.replace('Figure 5', 'Fig.~\\ref{fig:spdc_metrics}')
    p = p.replace('Fig. 6', 'Fig.~\\ref{fig:jsa_comparison}')
    p = p.replace('Figure 6', 'Fig.~\\ref{fig:jsa_comparison}')
    p = p.replace('Table 4', 'Table~\\ref{tab:validation_metrics}')
    p = p.replace('Table 5', 'Table~\\ref{tab:spdc_type_comparison}')
    p = p.replace('Table S3', 'Table S3 in SI')
    p = p.replace('Section 3', 'Supplementary Note S17 in SI')
    
    # Clean remaining double-dollar or markdown math in text
    p = p.replace('$$', '$')
    
    # Fix quotes and dashes
    p = p.replace('“', "``").replace('”', "''")
    p = p.replace('—', '---')
    
    # Fix citations
    p = p.replace('[8]', '\\cite{Lyu2025}')
    p = p.replace('[15]', '\\cite{shi2025spontaneous}')
    
    return p.strip()

# Read paragraphs
with open('scratch/results_full.txt', 'r', encoding='utf-8') as f:
    raw_lines = f.readlines()

paragraphs = []
current_para = []

for line in raw_lines:
    line_str = line.strip()
    if not line_str:
        if current_para:
            p_text = clean_paragraph(" ".join(current_para))
            if p_text:
                paragraphs.append(p_text)
            current_para = []
        continue
    if line_str.startswith('#'):
        if current_para:
            p_text = clean_paragraph(" ".join(current_para))
            if p_text:
                paragraphs.append(p_text)
            current_para = []
        continue
    if line_str.startswith('|') or line_str.startswith('+') or line_str.startswith('!['):
        if current_para:
            p_text = clean_paragraph(" ".join(current_para))
            if p_text:
                paragraphs.append(p_text)
            current_para = []
        continue
    if line_str.startswith(':') or line_str.startswith('---'):
        if current_para:
            p_text = clean_paragraph(" ".join(current_para))
            if p_text:
                paragraphs.append(p_text)
            current_para = []
        continue
    current_para.append(line_str)

if current_para:
    p_text = clean_paragraph(" ".join(current_para))
    if p_text:
        paragraphs.append(p_text)

# LaTeX environment blocks
fig_dispersion = """\\begin{figure*}[t]
\\centering
\\includegraphics[width=0.96\\textwidth]{figures/main/fig_dispersion.png}
\\caption{\\textbf{Anisotropic optical response, modal phase-matching landscape, and
  neural surrogate training convergence.}
  (a)~Principal refractive indices $n_x$, $n_y$, $n_z$ of monoclinic \\ce{NbOCl2}
  alongside Sellmeier dispersion model samples.
  (b)~Effective-index crossing cut at the design height ($h = 500.0\\,\\mathrm{nm}$),
  comparing the physics-informed model (PINN, solid lines) and standard data-driven
  baseline (DNN, dashed lines) against FDE training targets.
  (c)~Phase-mismatch landscape $\\Delta\\beta(w, h)$ over the audited design grid,
  showing the zero-crossing curve.
  (d)~Effective-index parity plot comparing PINN and data-driven DNN predictions
  against FDE data targets.
  (e)~Stage~1 (transverse solver) training and validation loss convergence histories
  (normalized) for the total loss, effective index, field profile, and modal overlap
  terms.
  (f)~Stage~2 (longitudinal propagator) training and validation loss convergence for
  the total, classical RK4 reference ($L_{\\mathrm{RK4}}$), classical CWE reference
  ($L_{\\mathrm{CWE}}$), quantum RK4 reference ($L_{\\mathrm{qRK4}}$), and quantum
  qCWE reference ($L_{\\mathrm{qCWE}}$) terms.}
\\label{fig:dispersion}
\\end{figure*}"""

fig_architecture = """\\begin{figure*}[t]
\\centering
\\includegraphics[width=0.96\\textwidth]{figures/main/fig_architecture.png}
\\caption{\\textbf{Master schematic of the NanoPhotoNet-MPM workflow.}
  Waveguide geometry, coordinate grid, wavelength, mode index, and polarization labels
  are used as surrogate inputs. Stage~1 transverse operator surrogate, where branch and
  trunk networks synthesize six-component modal fields and predict the corresponding
  effective index. Deterministic physics post-processing layer that converts modal
  outputs and material parameters into phase-mismatch and coupling inputs for
  longitudinal propagation. Stage~2 seeded coupled-wave propagator for the classical
  field envelopes $A_p(z)$, $A_s(z)$, and $A_i(z)$ under specified initial conditions
  and propagation losses. This fixed architecture figure defines the computational
  workflow; the following figures audit the physical validity, loss budget, phase
  matching, purity limits, and fabrication sensitivity.}
\\label{fig:architecture}
\\end{figure*}"""

fig_field_comparison = """\\begin{figure*}[t]
\\centering
\\includegraphics[width=0.96\\textwidth]{figures/main/fig_field_comparison.png}
\\caption{\\textbf{Transverse mode field reconstruction benchmarking for PINN and
  data-driven DNN baselines against the FDE solver.}
  Comparison of predicted and FDE-calculated normalized electric field magnitudes ($|E|$)
  at the optimal design point ($w^* = 283.13\\,\\mathrm{nm}$, $h^* = 500.00\\,\\mathrm{nm}$).
  Each row displays the predicted profile (left column), the FDE solver ground-truth
  reference (middle column), and the absolute reconstruction error (right column).
  (a)~Pump mode under the PINN solver.
  (b)~Pump mode under the data-driven DNN baseline.
  (c)~Signal mode under the PINN solver.
  (d)~Signal mode under the data-driven DNN baseline.}
\\label{fig:field_comparison}
\\end{figure*}"""

fig_spdc_metrics = """\\begin{figure*}[t]
\\centering
\\includegraphics[width=0.96\\textwidth]{figures/main/fig_spdc_metrics.png}
\\caption{\\textbf{SPDC performance and geometry sensitivity metrics of the uniform
  waveguide at the continuous model zero.}
  (a)~Coupled-wave propagation dynamics showing signal ($|A_{\\mathrm{s}}|^2$), idler ($|A_{\\mathrm{i}}|^2$),
  and pump ($|A_{\\mathrm{p}}|^2$) intensity envelopes (Model vs. RK4).
  (b)~Quantum coupled-wave expectation values showing photon numbers ($n_{\\mathrm{s}}$, $n_{\\mathrm{i}}$)
  and correlation ($|\\langle\\hat{a}_{\\mathrm{s}}\\hat{a}_{\\mathrm{i}}\\rangle|$) along $Z$ (Model vs. RK4).
  (c)~Pair generation rate (PGR) and coincidence-to-accidental ratio (CAR) as a
  function of pump power.
  (d)~Heralded second-order correlation function $g^{(2)}_H$ vs. time delay $\\tau$,
  showing antibunching at zero delay.
  (e)~2D contour plot of CAR vs. waveguide Width and Height, overlaying the
  phase-matching zero curve (dashed line).
  (f)~2D contour plot of Heralding Efficiency $\\eta_H$ vs. waveguide Width and
  Height, overlaying the phase-matching zero curve.}
\\label{fig:spdc_metrics}
\\end{figure*}"""

fig_jsa_comparison = """\\begin{figure*}[t]
\\centering
\\includegraphics[width=0.96\\textwidth]{figures/main/fig_jsa_comparison.png}
\\caption{\\textbf{Joint spectral amplitude (JSA) profiles $|f(\\omega_{\\mathrm{s}}, \\omega_{\\mathrm{i}})|$ and
  second-harmonic generation (SHG) conversion efficiencies across optimized SPDC families.}
  Row~1: Second-harmonic generation (SHG) conversion efficiencies in $\\mathrm{dBm}$ as a
  function of pump power in $\\mathrm{dBm}$ for (a)~Type-0, (b)~Type-I, and (c)~Type-II
  optimized configurations, comparing the CombinedPINN surrogate predictions and the
  exact analytical solution for the phase-matched design with a normal (unmatched)
  waveguide at a length of $L = 0.5\\,\\mathrm{mm}$, showing a $60\\,\\mathrm{dB}$ conversion
  efficiency enhancement. Insets show the normalized SHG yield as a function of pump
  wavelength $\\lambda_{\\mathrm{p}}$ centered at $775\\,\\mathrm{nm}$.
  Row~2: Joint spectral amplitude (JSA) profiles in wavelength space for (d)~Type-0,
  (e)~Type-I, and (f)~Type-II optimized designs under a pump bandwidth of
  $\\sigma_{\\mathrm{p}} = 0.5\\,\\mathrm{THz}$ and length $L = 0.5\\,\\mathrm{mm}$, yielding spectral
  purities of $P = 0.196$, $0.079$, and $0.350$, respectively.}
\\label{fig:jsa_comparison}
\\end{figure*}"""

tbl_validation = """\\begin{table}[htbp]
\\caption{\\textbf{Surrogate validation metrics.} All metrics are evaluated at the
  degenerate phase-matched geometry ($w^*=283.13\\,\\mathrm{nm}$, $h^*=500\\,\\mathrm{nm}$).
  MAE: mean absolute error; FWHM: full width at half maximum.}
\\label{tab:validation_metrics}
\\begin{tabular*}{\\columnwidth}{@{\\extracolsep{\\fill}}lc@{}}
\\toprule
\\textbf{Metric} & \\textbf{Value} \\\\
\\midrule
Index MAE (10-fold residual resampling) & $(4.16 \\pm 0.75) \\times 10^{-3}$ \\\\
Index 95th-percentile error & $9.57 \\times 10^{-3}$ \\\\
Pump-field overlap (at design geometry) & 0.928 \\\\
Signal-field overlap (at design geometry) & 0.981 \\\\
Phase-matched geometry & $283.13 \\times 500$\\,nm \\\\
Width FWHM ($L = 5$\\,mm) & 0.073\\,nm \\\\
Pump-wavelength FWHM & 0.627\\,nm \\\\
JSA purity, lossless & 0.122 \\\\
\\bottomrule
\\end{tabular*}
\\end{table}"""

tbl_comparison = """\\begin{table}[htbp]
\\caption{\\textbf{Pareto-optimal SPDC configurations identified by the genetic-algorithm
  search across Type-0, Type-I, and Type-II mode combinations.}
  $m_{\\mathrm{p}}$, $m_{\\mathrm{s}}$, $m_{\\mathrm{i}}$: pump, signal, idler mode indices.
  $P$: joint spectral purity at $L = 0.5$\\,mm.
  Idler survival at 5\\,dB/cm propagation loss is 95.9\\% for Design~1.}
\\label{tab:spdc_type_comparison}
\\begin{tabular*}{\\columnwidth}{@{\\extracolsep{\\fill}}lcccccc@{}}
\\toprule
\\textbf{Design} & \\textbf{$m_{\\mathrm{p}}$} & \\textbf{$m_{\\mathrm{s}}$} & \\textbf{$m_{\\mathrm{i}}$} & \\textbf{$w$ (nm)} & \\textbf{$h$ (nm)} & \\textbf{$P$} \\\\
\\midrule
Type-II & 4 & 0 & 1 & 592.0 & 270.0 & \\textbf{0.350} \\\\
Type-II & 4 & 0 & 2 & 610.0 & 280.0 & 0.330 \\\\
Type-II & 5 & 1 & 1 & 650.0 & 260.0 & 0.310 \\\\
Type-II & 5 & 1 & 2 & 660.0 & 290.0 & 0.300 \\\\
\\bottomrule
\\end{tabular*}
\\end{table}"""

# Re-assemble results and discussion section
output_lines = [
    "\\section{Results and Discussion}",
    "\\label{sec:results}",
    ""
]

# We will iterate through the paragraphs and write them.
# We will insert the figures/tables at the end of paragraphs that reference them.
for idx, p in enumerate(paragraphs):
    output_lines.append(p)
    output_lines.append("")
    
    # Check if this paragraph contains references to figures or tables
    if "DeepONet" in p and idx == 0:
        output_lines.append(fig_architecture)
        output_lines.append("")
    elif "Fig.~\\ref{fig:dispersion}(b)" in p:
        output_lines.append(fig_dispersion)
        output_lines.append("")
    elif "Fig.~\\ref{fig:field_comparison}" in p:
        output_lines.append(fig_field_comparison)
        output_lines.append("")
        output_lines.append(tbl_validation)
        output_lines.append("")
    elif "Fig.~\\ref{fig:spdc_metrics}" in p and "dynamics" in p:
        output_lines.append(fig_spdc_metrics)
        output_lines.append("")
    elif "Fig.~\\ref{fig:jsa_comparison}" in p and "genetic" in p:
        output_lines.append(fig_jsa_comparison)
        output_lines.append("")
        output_lines.append(tbl_comparison)
        output_lines.append("")

dest_path = 'manuscript/02_Source/sections/results_and_discussion.tex'
with open(dest_path, 'w', encoding='utf-8') as out:
    out.write("\n".join(output_lines))

print("Successfully compiled and wrote results_and_discussion.tex with", len(paragraphs), "paragraphs.")
