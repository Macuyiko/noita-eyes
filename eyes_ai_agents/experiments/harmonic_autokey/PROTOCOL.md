# N66 — Fourier/eigenvector whole-key recovery capability, synthetic only

## Model, reason and falsifier

Revisit the unresolved deterministic-increment mixed-autokey model:
  q(c_m[t])-q(c_m[t-1]) = s(p_m[t]) mod83,
previous RAW label0 at each panel reset; ordinary first symbols; one arbitrary
shared bijection q and 26 distinct nonzero letter increments s. This is a
HYPOTHESIS, not a Noita mechanism/language observation. N23/N24/N36/N38/N55
failed recovery and remain unchanged; N53's known-source result does not provide
a plaintext crib. N32's symmetric co-column seriation was another model, not
the directed transition operator used here.

New information/algorithm: if plaintext increments are independent draws from a
stationary distribution, the POPULATION transition matrix is a conjugated
circulant. Its nonconstant right eigenvectors, when eigenvalues are simple,
are Fourier characters exp(2*pi*i*k*q(x)/83). Their phase orders can recover q
up to affine gauge in one global assignment. This conditional identity does
NOT automatically hold for finite samples or ordinary language dependencies.
Test both assumptions, not more entropy-annealing starts/swaps or temperatures.

Falsifier: source leaks into fitting; wrong operator identity, eigensystem,
integer assignment optimum, profile score, gauge, call count or recovered key
claim =>INVALID_TEST. Failure to recover supplied positives is method UNKNOWN,
not a cipher/language exclusion. No post-outcome normalizer/eigenvector/rank/
smoothing/gate change or additional fit is allowed.

## Frozen inference and exact budget

Only each panel's floor(2*n/3)prefix, total688cells, enters inference. Include
reset0->first and all subsequent prefix transitions. C[u,v]counts directed
RAW transitions. P[u,v]=(C[u,v]+1/83)/(sum_v C[u,v]+1), fixed Laplace mass1.
One numpy.linalg.eig(P) per fit; discard ONLYthe eigenpair with eigenvalue
closest to1(tie lowest returned index). Retain every other pair, not just a
favorable frequency or eigenvalue. Numerical failure =>UNKNOWN, no exclusion.

For each right eigenvector v, if any |v[x]|<1e-12, retain SKIPPED_ZERO_COMPONENT.
Otherwise use unit complex points z[x]=(v[x]/|v[x]|)*conj(v[0]/|v[0]|).
Fix q_raw(0)=0. Assign rows x1..82 bijectively to roots r1..82, minimizing
integer cost round_half_up(1e6*|z[x]-exp(2*pi*i*r/83)|^2). Exactly ONE82x82
linear assignment per usable eigenvector, scipy.optimize.linear_sum_assignment;
independent integer dual feasibility/equality certificates validate optimality.
No iterative refinement, eigenvector combinations or new qproposals.
Affine normalize assigned q by multiplying inverse(q(1)) mod83. This fixes
q(0)=0,q(1)=1 without losing an arbitrary true wheel/increment relabeling.

Select over ALLcandidate qby exact integer profile product product_d n_d^n_d
for decoded nonzero prefix increments, ties lexicographically smallest q.
Equivalent to N36's entropy objective, but candidates now come from a distinct
global directed spectral reconstruction, not its local/block search. Retain
every eigenpair/assignment/q/score/count/cost hash, including duplicate q.
Score selection is heuristic, NOTan identification or optimality theorem over q.
Freeze selected qbefore evaluating suffix membership, exact truth agreement and
truth profile scores. Do not use truth for eigenpair selection or initialization.

At most82assignment calls per full fit,16fits=1312calls; no restarts/native
solver/wall/conflict cap. Every fit gets same rule/budget. Candidate generation
must complete even if a good/true candidate appears. Missing ANYof83prefix raw
labels =>UNKNOWN_COVERAGE/no fit, retained without replacement. This gate avoids
pretending unseen positions were identified. No actual Noita/control/letter/
source-offset fitting is authorized by N66, EVENif calibration passes; a later
target/meaning pipeline needs its own protocol and informative controls.

Pre-execution terminology clarification: SciPy's explicitly specified linear
assignment uses a native backend, and those calls AREcounted. "No native solver"
above means no external cipher SAT/CP search/proof API; it does not pretend the
assignment/eigensystem libraries are pure Python. Record their binary hashes.

Pre-execution fixture details: ideal operators i0..15 use n5if i even else7,
i16..19 use83; Random(seed('ideal',i)) draws q=[0]+sample(1..n-1,n-1), then
3distinct increments sample(1..n-1,3) with weights1,2,4. Each row has those7total
counts. Assignment fixtures use m2+i%6, Random(seed('assignment',i)) draws m
angles uniform[-pi,pi], cost to all mroots quantized by the same fixed rule.
Profile fixtures Random(seed('profile',i)) generate two no-double rows of lengths
20/21, resetting raw0; exhaust all120n5q, including non-normalized gauges.

## Fresh plants, controls, evaluation and gate

Seed(role,i)=first4SHA256bytes big-endian of N66|2026102966|role|i masked31bits.
All8positive keys Random(seed('key',i)):q=[0]+sample(1..82,82),then26distinct
increments sample(1..82,26). Record exact original/normalizedq/increments/key/
plaintext/raw/source hashes; eight positive key hashes must differ.

Use pinned Frankenstein resource from N43/N53:
experiments/reserve_plaintext/resources/frankenstein.txt SHA256
2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42;
strip Gutenberg START/END wrappers, NFC, lowercase, retain ASCIIa..z only.
332392letters SHA25663244c5c6ef04be8a8ba7167a320a43c250a5c313fdfe36b6ad86d038a6bd433.
Its text was exposed previously; new keys are domain-separated, not new authors.

i0..3:1036IIDnumeric letters via Random(seed('plain',i)).choices(0..25,
weights=full normalized source monogram counts,k=1036). This calibrates the
conditional independent-increment assumption, not meaningful prose.
i4..7:consecutive1036letter passages at offsets120000+5000*(i-4), no retries.
Split into canonical panel lengths99,103,118,102,137,124,119,120,114, reset raw0.

For EACHpositive make one paired control: independently shuffle EACHpanel's
prefix and suffix plaintext letters with Random(seed('shuffle',i)), in canonical
panel order, then encrypt under the SAMEq/s. Preserve panel/split plaintext
histograms/lengths/no-double mechanics, not ciphertext motifs. These are
synthetic dependence controls, NOTstructure-preserving Noita nulls or independent
source replications. Each gets its own raw-prefix-only eigensystem/assignments;
no warm start, shared fit or known key. Finish all16fits regardless of failures.

Require ALL8positives complete, exact normalized qfor ALL83labels, prefix
increment support<=26, >=90percent frozen suffix membership in prefix support.
Report every paired-control outcome too. This calibrates STRUCTURALkey recovery,
not letter/meaning recovery. Wide-support membership does not substitute for
exactq. Any fail/UNKNOWNmeans recovery gate FAILED, zero actual/letter fits.

## Preflight and independent audit

Before finite-sample fits:
-16exact population operators, n5/7alternating, random qwithq0=0and3random
 distinct nonzero increments weighted1,2,4; plus4n83same recipe. Every nonconstant
 Fourier vector is an eigenvector; unequal rational weights break multiplication
 symmetry. Require selected exact normalizedqwith this information-rich supplied
 operator. NOTa finite-source recovery or language gate.
-32integer phase/cost matrices n2..7cycle, exhaustive assignment optimum and
 independent integer dual check.16n5allq/profile score oracles for literal counts,
 gauge invariance and maximum product. Positives do not license exclusions.
-Check true Fourier eigenvector identities against direct coordinate transitions,
 source/prefix-only input hashes, zero-component/constant-mode rejection,
 wrong eigenvector/cost/assignment/score/gauge, suffix leak and call-budget guards.

Independent checker imports no producer: reconstruct C/Pfrom source coordinates,
validate ALLreturned right eigenpairs by literal complex residuals; independently
rebuild each quantized assignment matrix from stored vectors, certify each
optimal assignment by integer difference-graph potentials; reproduce every
candidate q/profile score/selection; regenerate all resources/keys/controls;
verify every full1036cell physical-wheel replay, suffix/truth diagnostic and
admission. Exact float cost hashes are checked; numerical uncertainties retained,
not exclusions. Library/binary/version/code/input/key hashes preserved.
Separate same-agent code, not independent human review or proof qglobally optimal.

Sole canonical analysis corpus data/corpus.json full1036/hash
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
loaded for shape/integrity ONLY. Zero target transitions/fits. Original positions
zero-based/header-inclusive/half-open. Synthetic688/348split frozen; no historical
unseen Noita holdout claimed. Preserve original failures/reports/writers; append
scoped ledger/review ledger-only manifest/run python -B verify.py. Actual historical
mechanism/key, meaningful nine-panel plaintext and independent distinguishing
validation remain the full active objective, not replaced by spectral calibration.
