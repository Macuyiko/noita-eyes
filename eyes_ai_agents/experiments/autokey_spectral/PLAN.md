# Spectral initialization for mixed-alphabet ciphertext feedback: recovery first

Same broad feedback family as N23/N24/N36, now a separately named visible-IV
framing: q(c_i)=q(c_(i-1))+s(PT_i)mod83; raw0is visible initial state, all following
cells inputs. One arbitrary shared permutation q, one distinct NONZERO increment
per plaintext character, no repeated-plaintext premises. EN37/FI40lowercase,
digits, space profiles are hypotheses, not observed alphabets/languages.

New method: estimate the row-stochastic transition table from679prefix
transitions, rawcurrent[1:floor(2*n/3)). In the ideal IID-input case its entries
are g(q(j)-q(i)), a permuted circulant matrix. Its right eigenvectors are Fourier
characters exp(2*pi*i*k*q(i)/83). Nonzero modes give the hidden circular ordering
up to affine gauge. Natural language and finite counts need not obey IID;
whether the method works at this length is an EMPIRICAL gate, not a guarantee.

Compute all83eigenpairs, discard the eigenvalue closest to1. Sort remaining82
by decreasing modulus, eigenvalue angle, original index. Each eigenvector's
phase order gives permutation ranks, normalized q(0)=0,q(1)=1. Ties in phases
use label index. Rank82starts by training increment-entropy objective. Refine
top8with unchanged N36single-swap kernel,250000proposals/start,10->.05temp.
Highest training objective selects, not any truth/heldout match. No dedup or
mode filtering after results. Empty transition rows become uniform rows.

Compare82random gauge-fixed starts under EXACT same rank/top8/refinement
budget. Random arm is an initialization comparison, not a cipher null. Frozen
spectral-selected q alone determines admission. Maximum4cases*2arms*8starts
*250000=16million proposals.600second per-arm between-start safety guard.

Fresh known-key EN and FI sources use source-length-only fractional offsets
1/3and2/3within the last20percent after reserving1027cells. Both source/keys
created before fitting. Arbitrary full83permutations, nonzero distinct input
increments, independent visible initial states per panel; no retries or coverage
filter. One fresh cryptographic draw per language plus a global raw-label
renaming gives4cases, NOT4independent sources. Nine full panel shapes1036;
modeled1027body cells. Previous state carried across348suffix transitions.

Preflight: exact ideal circulants n5,7,11,83 must recover affine-normalized
ordering in all nonconstant modes; supplied-key encryption/replay; no doubles;
coordinate/full-source-length checks. No Noita fit. For ENpair, then FIpair,
freeze BOTH arm outputs before comparing truth. If spectral-selected q is not
EXACT83/83in either member of a pair, stop: remaining pairs and all target/
control/language fits UNRUN. A failure is a method limit, NOT cipher exclusion.
No extra seeds, centering, symmetrization or neighborhood/budget changes.

If ALL4exact-q gates pass, further full-pipeline work still needs a prospective
unknown-character-map recovery gate; stage1success is not plaintext recovery
or permission to call a spectral ordering the Eyes key. This run ends with
stage1outcome and exact artifacts, not an uncalibrated target fit.

All1036sole data/corpus.json cells loaded/hash-checked, used only for shape in
this stage. Raw coordinates zero-based/header-inclusive/half-open. Prefix679
transitions vs348suffix; full data repeatedly exposed, no blind target status.
Independent audit: direct per-step differences/Counter entropy vs edge cache,
transition counts/eigen residuals and phase-rank projection, fresh source/key/
renaming/suffix replay and normalization, all82start selections/recorded8best
and final keys/scores/schedules. Unchanged N36kernel hash-bound; no claim of
independently replaying all16million stochastic proposals in this new audit.
Record exact corpus/source/key/code hashes, source exposure and stopped jobs.
