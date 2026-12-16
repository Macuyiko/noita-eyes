# N685: exact integer Gram separation for pair-readout geometry

Frozen before this diagnostic,2026-11-12. Same unestablished13-card unordered
pair78+5aux readout; no key, plaintext or mechanism established. N684 failed
its recovery gate. This is a different global-geometry inference ingredient,
not an annealing retry or a claim to recover the actual chart. Sole corpus
data/corpus.json remains full1036, previously inspected; all raw positions
zero-based/header-inclusive/half-open. No new alignment or crib assumed.

Let B be83x13 incidence: two ones in a pair-label row, zero in auxiliary
rows. Then G=B B^T has diagonal2*active and off-diagonal adjacency1 iff
two pair labels share a card. For any integer vector v,
v^T G v = ||B^T v||^2 >=0. Therefore the exact linear inequality
sum_i 2*v_i^2*active_i + sum_i<j 2*v_i*v_j*adjacency_ij >=0
holds for EVERY chart, irrespective of auxiliary membership. No products
of unknown graph variables, guessed card names or eigenvalue tolerances.

Question/falsifier: can this global necessary property give exact sparse
separating inequalities for the five already exposed wrong N614 degree-only
graphs and N615 first failed graph? Any negative quadratic sum on a true
incidence graph would invalidate the implementation. Historical candidates
were selected by their prior failures; this is retrospective, not a blind
source recovery, control p-value, target-native fit or model exclusion.

Use NumPy2.5.4 eigendecomposition only to PROPOSE negative vectors: take
the lowest eigenvector, scale maxabs to16 and round to integers. Verify exact
negative quadratic value. If needed try scales32,64,128,256,512,1024 (frozen).
Greedily remove one nonzero coordinate at a time if negativity remains,
choosing the removal with lowest exact resulting value then lowest index.
Stop when no deletion retains negativity; divide by coefficient gcd and
orient first nonzero positive. Save the exact dense/sparse integer vector,
matrix value, inequality coefficients and every deletion. No floating-point
negative value alone is a certificate; no certificate means UNKNOWN.

Budget: six historical graphs only, finite scales/deletion, nominal30 seconds.
Calibration: sixteen fresh random complete13-card charts with five auxiliaries
seed685000..685015 plus three known N614 plants. Check exact G=B B^T,
G^2=11G+4aa^T, rank/eigenvalues only as diagnostics, and every learned
inequality against all true charts using exact integer arithmetic and the
sum-of-squares identity. Check two tiny explicit negative/positive examples.
Same certificate-generation procedure also runs on positives, where no
negative integer certificate may exist. These are algebraic soundness controls,
not statistical nulls. No actual selection/language fitting or split.

Independent standard-library audit reconstructs matrices from raw graph
entries, exact quadratic sums, deletion trace/greedy terminal state,
coefficients and globally valid inequality formula. It regenerates all fresh
charts and uses direct per-card sums for the positive checks; numerical
eigenvectors are not needed for certificate validity. Validate historical
degree/membership/partial-map invariance, including original policy scopes.
Record every exact input/code/key-chart/result hash, ledger and baseline
verifier. Do not interpret a retained PSD graph as a card chart: eventual
acceptance still needs explicit star reconstruction and map replay.
