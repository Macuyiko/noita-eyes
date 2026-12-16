# N747: rank-constrained reflection for thirteen-card pair geometry

Model: the existing 78 unordered pairs of thirteen cards plus five separately
preserved auxiliary outputs, under the same four common-input/relative-action
hypotheses. Infer only the largest connected label component, provided its size
is at least 67; it must consist of normal pairs. No other corpus cells are
discarded or replaced; this is an explicit necessary reduction from all1036.

For pair-incidence matrix B, G=B B^T has diagonal2, binary off-diagonal entries,
is positive semidefinite, and has rank<=13. Relative maps preserve its entries.
Use a reflection iteration between (A) exact transported binary-entry matrices
and (B) rank<=13 positive-semidefinite matrices. These are necessary sets;
accept only an exact reconstructed thirteen-vertex simple root graph AND four
explicit card permutations replaying every retained raw map edge. Numerical
residual or low rank alone is not success. This is not full physical recovery.

Algorithm frozen before timed runs: X <- X + P_B(2 P_A(X)-X)-P_A(X), sixteen
independent Gaussian starts with off-diagonal mean22/77 and standard deviation
0.3, diagonal2, seeds747000..747015. P_A rounds each transport class's mean
at0.5, diagonal2; P_B uses the top13 nonnegative eigenvalues. Check exact root
geometry when PSD/rank squared defect<1e-8. Log best defect every100iterations.
No tuning, restarts, hints, changed ranks, or extra time after evaluation.

Budget180seconds per dataset, sixteen processes, one BLAS thread each. First
paired EXPOSED N686000 geometric plant (not a full physical source); if recovered,
test fresh geometric plant747100 (generation recipe copied locally, no old
framework import), then actual only if both pass. If fresh main component<67,
do not fit it; report failed structural gate rather than select another seed.
Same fitting/selection budget for every admitted dataset. No negative/null
controls or pvalue claim: this is a capability gate, not signal measurement.
Failure is UNKNOWN, never exclusion. A compatible actual chart is not a key.

Preflight/recovery: known charts satisfy both sets, independent root extraction
recovers dense partial line graphs (at most11 missing edges), and perturbations
fail exact replay. Verify projection class means and PSD eigen-residuals, hash
sources/code/corpus. All actual data previously exposed; no blind heldout split.
Keep actual unrun if a positive fails. Record timings and iteration counts;
no fabricated presolve/branch metrics for this non-SAT algorithm.
