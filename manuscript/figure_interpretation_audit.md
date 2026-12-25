# Figure-by-Figure Interpretation and Anomaly Analysis
## Figure 1
Retains the existing architecture schematic as the single fixed master workflow figure. It defines the model/data path but is not used as evidence for physical validity.
## Figure 2
Shows dataset retention, target guided-mode availability, FDE loss anomalies, and profile normalization. Negative loss entries are numerical artifacts in the solver export, not usable gain evidence.
## Figure 3
Contrasts FDE and surrogate phase matching and shows that index residuals can exceed the phase-matching tolerance scale for a 5 mm device.
## Figure 4
Demonstrates that the implemented overlap proxy is not equivalent to electric-field or triple-field nonlinear-overlap proxies.
## Figure 5
Separates ordinary propagation loss from nonlinear conversion. Loss explains survival reduction but not spontaneous growth.
## Figure 6
Shows that the classical ODE cannot create signal/idler fields from zero seed and that implemented K values are too small for strong seeded growth.
## Figure 7
Summarizes training convergence and direct checkpoint validation. The surrogate is credible for interpolation but not for claims outside its physics model.
## Figure 8
Identifies the purity bottleneck as symmetric degenerate group-velocity structure rather than uniform loss.
## Figure 9
Shows that loss changes herald survival and net yield while leaving normalized JSA purity nearly fixed.
## Figure 10
Quantifies fabrication tolerance, retuning, and dominant bottlenecks. Phase-matching tolerance is the hardest practical constraint.

Generated files:
- `manuscript\figures\fig_architecture.png`
- `manuscript\figures\fig_master_02_data_audit.png`
- `manuscript\figures\fig_master_03_phase_matching_audit.png`
- `manuscript\figures\fig_master_04_overlap_audit.png`
- `manuscript\figures\fig_master_05_loss_amplitude_audit.png`
- `manuscript\figures\fig_master_06_cwe_source_audit.png`
- `manuscript\figures\fig_master_07_surrogate_validation.png`
- `manuscript\figures\fig_master_08_jsa_purity_audit.png`
- `manuscript\figures\fig_master_09_loss_collection_audit.png`
- `manuscript\figures\fig_master_10_tolerance_bottlenecks.png`
