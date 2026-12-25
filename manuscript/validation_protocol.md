# Validation Protocol and Findings

1. Data integrity: load both FDE index tables, guided masks, loss tables, and field profiles; reject any target pair missing finite guided pump or signal entries.
2. Index validation: compare checkpoint-predicted effective indices with FDE targets over the retained paired grid.
3. Field validation: reconstruct pump and signal profiles from the checkpoint and compute signed-vector overlaps against the profile tensor.
4. Coupling audit: compare the implemented two-field K proxy with an electric-field-only overlap and a simple triple-field proxy.
5. Loss audit: convert dB/cm to Np/m and propagate analytic field and power survival factors.
6. Propagation audit: solve the classical coupled-wave equations independently across seed, K, and phase-mismatch sweeps.
7. Purity audit: compute a Schmidt decomposition of an independent symmetric-degenerate JSA model and sweep length, pump bandwidth, loss, and signal-idler group-index asymmetry.
8. Claim audit: classify each manuscript claim as directly verified, model-supported, hypothetical, or unsupported.

The validation results are stored in `manuscript/results/scientific_audit.json`; figure integrity checks are stored in the same file.
