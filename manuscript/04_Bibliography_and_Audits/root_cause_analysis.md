# Root-Cause Analysis

## Signal and Idler Amplitude Degradation

The dominant cause is not a failed neural optimizer. The longitudinal equations are classical seeded coupled-wave equations. With zero signal/idler seed, the signal and idler remain exactly zero because no quantum vacuum source term is present. With the training seed scale of 1e-3, the output remains seed-scale when K is in the implemented dimensionless-overlap range. At 5 mm, loss alone gives amplitude survival factors of 0.750 for the pump and 0.891 for the signal/idler.

Secondary contributors are the use of a unitless overlap proxy as if it were a physical nonlinear coupling coefficient, profile preprocessing that normalizes away absolute power, and phase-mismatch sensitivity that makes the coherent interaction length extremely short away from the zero crossing.

## Purity Limitation

The purity bottleneck is mainly physical/design-level: a degenerate signal=idler mode family has insufficient group-velocity degrees of freedom to rotate the phase-matching function away from the pump-envelope correlation direction. Constant propagation loss changes survival and heralding efficiency but leaves the normalized JSA shape nearly unchanged. The independent audit gives lossless purity 0.0110 and lossy purity 0.0110 for the same symmetric-degenerate validation point.

## Implementation-Related Limitations

- The overlap calculation mixes electric and magnetic channels in a simple correlation and ignores the chi(2) tensor contraction.
- The profile tensor is peak-normalized, not power-normalized to physical modal power.
- The Stage-2 propagator is validated against the same classical RK4 model used in training, so it verifies interpolation of that ODE, not spontaneous quantum-pair generation.
- Several manuscript claims previously mixed results from different assumptions; the revised text must report them as separate scenarios.
