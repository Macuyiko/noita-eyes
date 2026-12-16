# Spectral autokey recovery fails the first fresh-key gate

The new Fourier/eigenvector initialization does not recover the first fresh
known key. Both the original English fixture and its global relabeling return
only3of83correct affine-normalized key positions, including two fixed anchors.
The Finnish pair and ALL Eyes/control/language fits remain UNRUN. This is a
method failure, not a cipher/alphabet/language exclusion or a claim of absent
information in the real puzzle.

| Same English fixture | Spectral selected q matches | Random-start selected matches | Spectral input support | Random input support |
|---|---:|---:|---:|---:|
|Original labels|3/83|2/83|70|71|
|Global relabeling|3/83|4/83|68|73|

These are two equivalent views of ONE cryptographic/source draw, not independent
replications. Wide selected supports do not witness the declared37character
deterministic cipher. True key training score2572.661exceeds spectral1877.133/
1869.158and random1826.755/1853.632. Truth was compared only after BOTH arms
and BOTH views were frozen. Neither truth nor suffix selected a mode/restart.
No source/seed/budget/neighborhood variant follows this failure.

## Model and new inference

Candidate q(c_i)-q(c_(i-1))=s(PT_i)mod83, arbitrary shared83label ordering q,
distinct nonzero increment per plaintext character. Raw0is a visible initial
state and remaining raw cells are inputs. EN37/FI40lowercase/digits/space are
test profiles, not recovered alphabet limits. Initial group positions can
differ per panel because their labels are visible. No plaintext equality,
isomorph identity or group identification is imposed. Nonzero increments imply
no adjacent raw doubles for every input, without fixture rejection/filtering.

In an ideal IID-input population, transition probability P(i,j)=g(q(j)-q(i))
is a relabeled circulant. Its right eigenvectors encode Fourier phases of q.
We tested phase ordering of ALL82nonconstant modes, affine-normalized q0=0,
q1=1. Training increment-entropy ranks the82initial keys; the top8receive the
unchanged N36swap refiner (250000proposals each). Highest training score wins.
An equal82random starts/top8/refinement budget supplies an initialization
comparison, not a cryptographic null. No extra mode selection or truth search.

Ideal exact circulants at prime degrees5,7,11,83pass: ALL102nonconstant
eigenvector phase orders recover their true affine-normalized ordering. This
validates the exact mathematical construction, not practical estimation from
short correlated natural-language data. The actual cause of finite-sample
failure is not established by the ideal pass or the poor key match.

Both fresh source keys were prepared before fitting. Exposed English/Finnish
books were lowercased/NFCnormalized with digits and spaces, source excerpt starts
fixed from reserved last20percent lengths (1/3EN,2/3FIeligible range). Nine
panel shapes total1036including visible starts;1027plaintext characters. One
arbitrary83permutation, distinct nonzero increments and independent visible
starts per panel, no key/source/coverage resampling. The English training
prefix visits82labels, not83. This prevents claiming validation on full83label
prefix coverage; it does not by itself explain losing80key positions. The
missing coordinate could be constrained by the remaining permutation once
other coordinates were recovered, so no impossibility claim is made from it.

Prefix training uses679transitions at rawcurrent[1:floor(2*n/3)), with348
suffix transitions unused in fitting. Actual corpus values were loaded and
hash-checked only for full shapes, never passed to a fitter. All actual data
had already been exposed historically; there is no blind target claim. Raw
coordinates zero-based/header-inclusive/half-open. Subsequent feedback would
carry the actual previous cell across a suffix boundary, not reset there.

## Audit and stop

Both English views completed:4arms*8starts*250000=8million proposals, plus
82initial scores per arm. The prospective maximum16million for both language
pairs was not consumed: the ENpair failed the exact83/83gate and stopped the
protocol. The FI source/key is retained and replayed but not fitted. No unknown
character-map language gate or target fit was attempted. All processes ended
normally, no timeout, repairs or scientific parameter changes.

Independent check.py imports no producer. It reconstructs transition tables
from individual source pairs, checks every saved eigenpair residual and vector
normalization, mode/DC ordering and phase-to-rank projection. All82start keys
and their direct Counterentropy scores, top8choices, selected/best/final scores,
permutation/gauge validity and proposal schedule hashes agree. Source text
normalization/excerpt rules, full supplied-key encryption, input/code uniqueness,
global renaming, truth normalization and input/source/key/code/plan hashes pass.
It replays both prepared sources and verifies stopped-job scopes. The unchanged
N36kernel is hash-bound; this new audit does not independently replay every
one of8million stochastic proposals. Numerical eigenvector residual tolerance
is1e-8, not a decryption confidence interval.

Result SHA256:1330e8793c5529e538ae94d9b7853de7d1c05d604114e51bb2f7e340fca731c1.
All exact keys/inputs/source/code hashes and frozen arms:result.json. Independent
receipt:check.json. Run run.py then check.py using cached numpy2.3.5/numba0.62.1
under uv Python-Xutf8-B. No old workspace code or large framework imported.

Decision: park this spectral+unchanged entropy-refinement method at its frozen
gate. Do not call ideal Fourier recovery a usable Eyes key method, widen mode/
temperature/budget variants after failure, or interpret failure as a feedback-
cipher exclusion. No historical mechanism, key or plaintext is recovered.
