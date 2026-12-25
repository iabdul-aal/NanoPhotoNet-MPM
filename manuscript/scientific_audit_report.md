# Scientific Audit Report

## Scope

This audit re-evaluated the NanoPhotoNet-MPM workflow from the local FDE tables, field-profile tensor, checkpoints, training metrics, and manuscript result files. The analysis deliberately separates directly observed FDE evidence from surrogate-derived and hypothetical design claims.

## Key Findings

- The retained modal database contains 70 paired geometries from the original 100 width-height grid points.
- The target-mode effective-index MAE of the loaded checkpoint is 3.965e-03; the 95th percentile absolute error is 9.565e-03.
- The implemented overlap is a bounded, dimensionless two-field correlation. Its median value is 0.018, but it is not a physical chi(2) coupling coefficient with units suitable for absolute propagation.
- With the implemented K range, seeded classical signal/idler amplitudes remain seed-scale. Zero seed gives exactly zero signal/idler growth in the classical ODE.
- The best audited-grid JSA purity under the independent symmetric degenerate model is 0.0110; uniform loss changes collection probability but does not materially improve spectral factorability.

## Evidence Standard

Directly supported: FDE grid coverage, checkpoint compatibility, index residuals, field-overlap reproduction, loss-only survival, seeded-CWE behavior, and symmetric-degenerate JSA purity trends.

Supported as model hypotheses: continuous phase-matching zero and fabrication retuning slopes.

Not supported without new experiments: absolute pair rates, experimentally measured HOM visibility, high-purity unfiltered photon pairs, and off-grid fabrication-ready claims.
