# N198: temporal cross-moment permutation estimator

Frozen before generation/fitting. N188 conditional IV/common83reset/non-top
emit-swap-then-arbitrary-reserve model, support<=30, unknown u/G/A. Body
token x at time t must satisfy G^t(x) in A. No language, crib, alignment or
cycle-type restriction. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All1036 actual cells previously exposed. Only original full[0:floor(2*n/3))
prefixes can enter fits; 679body plus9IV,348suffix withheld from fitting.
Coordinates zero-based/header-inclusive/half-open; t=fullpos-1.

New inference: normalized empirical token frequencies f_t; maximize
sum_x C[x,G(x)] for C=sum_t f_(t+1) f_t^T, one global integer Hungarian
assignment. Exact weights use LCM of adjacent panel-count products, so all
times contribute equally. All83 heads tried once. For each candidate G the
minimal required A is the union of G^t(x) over prefix observations. Select
minimum |A|, then maximum C score, then minimum head. No refinement/restarts,
truth hints, SVD, native solver or alternate scoring after evaluation.

Justification (source-model conditional): for uniform independent selectors,
latent b_t(x)=1[G^t(x)inA], f_t=b_t/|A| in expectation and across adjacent
times independent. Ideal C=P_G K, K=sum b_t b_t^T, PSD. Assignment G scores
trace K; any alternative differs by half the sum of squared distances
between permuted temporal columns. Any optimum therefore respects every
ideal one-step recurrence, even if K is singular. Ideal recovery does not
guarantee finite-sample recovery or uniform selectors for Noita.

Calibration: exhaustive n2..5 reserve permutations/support subsets using
entire ideal membership rows t0..n, including empty A, verify assignment
optimality, recurrence and replay. Small arbitrary cost matrices checked
against exhaustive permutations and dual certificates. Two fresh physical
sources198001/198002, arbitrary83deck/82reserve permutation/30 selectors,
randomIV/uniform independent selectors at nine original lengths, no rejection.
Related global views198101/198102, not independent sources. Two controls
198201/198202 shuffle true-head normalized tokens independently within each
panel's prefix and suffix, then invert ownership to raw output. They preserve
IVs and true-head per-panel split counts, not pinned motifs or all-head counts;
source-estimator diagnostic only, not Noita significance controls.

Budget: all6datasets x83assignments, deterministic exact Hungarian. Each input
matrix one optimum, no retries. Python60s safety per dataset checked between
heads; timeout UNKNOWN, no exclusion. All four original/global source views
must return verified prefix witnesses with |A|<=30 before ANY actual/control
Noita fits. If gate fails, all actual fits UNRUN. No surrogate edge accuracy
or ideal result rescues gate. Freeze each selected key before suffix membership
diagnostic. This is mechanical compatibility, not character/key identification.

Independent checker: literal physical source replay, separate ownership
normalization, all83 per-dataset score matrices, dual feasibility/equality,
permutations, required support unions, selection, source/global/control hashes,
suffix membership. No imports of producer. Exact input/key/code hashes retained.
Failure falsifies this estimator's capability at this sample size, not the
arbitrary-reserve family. No p-value, language or historical mechanism claim.
