# N23 — mixed cipher alphabet, ciphertext-autokey recovery capability

## Model, motivation and relation to earlier work

The cached Analytical Overview sections Standard and Mixed Alphabets and
Ciphertext-keyed Autokey explicitly distinguish mixed from numeric alphabets.
That is a classical hypothesis, not developer/authorship evidence. N07 tested
only numeric-alphabet differences. This experiment removes that unestablished
ordering assumption, not N17's alphabet restriction after inspecting its output.
An arbitrary letter map after a logarithm still merely reparametrizes N07;
here the NEW unknown permutation is BEFORE taking ciphertext differences.

For each panel, include ALL symbols and reset previous raw label to0:

    d_i = (q(c_i) - q(c_(i-1))) mod83; c_(-1)=0
    plaintext_i = F(d_i)

q is ONE unknown permutation of0..82; F one static83-entry character map.
Gauge q(0)=0,q(1)=1 loses no generality: translation cancels and nonzero scale
is absorbed into F. Search only coordinates of raw labels2..82. No unknown
per-panel reset, key phase, header exception, crib or plaintext alignment.
Affine q alone would be equivalent to N07; arbitrary nonaffine q is the new
key degree of freedom. N01's exact rejection IF its three windows differ by
constant hidden83-cycle shifts remains unchanged: those plaintext-repeat
assumptions are NOT imposed or claimed here.

The code stream inverts via a coordinate running sum and q inverse. Nonzero
d guarantees no adjacent raw doubles; carrier choices among F's preimages
remain unestablished entropy. No fitted key/likelihood alone identifies a
historical encoding or plaintext. A real lead must have coherent COMPLETE
meaning and frozen suffix generalization relative to ALL16controls, followed
by separately evidenced solution replay/meaning.

## Fixed method, data, split and budget

Sole analysis corpus data/corpus.json, all1036symbols, unchanged. Coordinates
zero-based, header-inclusive, half-open. Fit only first floor(2*n/3)positions
of each panel (688total); derive prefix differences using preceding prefix
cells only. No suffix values enter inference. Freeze highest training-score
key before deriving/scoring all348suffix characters. All Noita data were
previously exposed: retrospective evaluation, not blind historical prediction.

Use unchanged N06four EN/FI space/letter alphabets, pinned sources, 70%language
training and Markov-plus-monogram-KL score. NEW optimizer is parallel tempering:
8replicas at temperatures[0.5,1,2,4,8,16,32,64];2,000rounds,1,000proposals per
replica per round=16million proposals perfit. Per proposal60%Fmutation (80%
single reassignment,20%two-entry swap, as N06),40%swap qcoordinates of two
uniform labels2..82. Initial qcanonicalrandom, Fdrawn from language unigrams.
Alternate neighboring-temperature exchange pairs after each round, with exact
Metropolis ratio (score_b-score_a)*(1/T_a-1/T_b). Replicas are NOT independent
restarts. Record exchange/proposal/acceptance counts and best keys pertemperature.
600second safety timeout, checked between rounds; timeout UNKNOWN, never exclusion.
Warm up compilation before timing. No extra rounds/seeds/temperatures after
evaluation. Target and controls, if admitted, get the same selection/search budget.

Local-update insight: changing q(a) affects ONLY code cells whose current OR
previous raw label is a, not the whole later stream. Maintain exact dynamic
code-position buckets, character counts and affected quadgram caches. Tests
must verify accepted/rejected trials, q/F changes, bucket membership, scores,
exchange logic, gauge and frozen best-state replay against complete recomputation.
This is not an endpoint-rank optimizer variation or a changed language objective.

## Capability gates, controls and staged admission

Preflight ALL mode/resource lengths before fitting. Two new1036character
passages permode from reserved70–80%source band, offsets9000/11000. Earlier
resource excerpts/sanity tests and other starts were exposed; modes can share
words and are not independent sources. Do not replace unavailable passages.

For each plant, draw fresh canonical q. Allocate82nonzero code labels among
occurring plaintext letters greedily by frequency/(count+1), at least1each,
capped by frequency; no need for two carriers on doubled plaintext because
nonzero increments already forbid ciphertext doubles. Pick code uniformly in
its pool, invert q to emit raw symbols. At most100carrier draws must observe
all82usable codes AND all83raw labels; otherwise UNKNOWN_CARRIER, no replacement.
F(0)=0 is arbitrary/unused in these plants, not a recovered character.

Stage1: synthetic-only fitting. Both plants per mode must recover>=90%TRAIN
AND suffix characters, beat best constants on both splits, finish all rounds,
and pass unchanged N06objective sanity. Independent scalar/actual-coordinate
audit must verify these gates BEFORE any Noita/control fitting. Failed gates
mean solver UNKNOWN for this family/language, not exclusion. Oracle true-key
scores may be reported as a preregistered no-refit diagnosis only, never used
to change parameters or select a replacement key.

Stage2 only for independently admitted modes: one target and16controls.
Reuse N18's stronger conditional controls: N15mask-pinned labels fixed per
panel, others permuted only within equal(TRAINcount,SUFFIXcount)buckets.
Preserve ALL known motif/copy values, each labeled panel/split histogram,
within-panel equality/isomorph shapes, full alphabet and no doubles. Require
each draw changed and not equivalent to one global raw relabeling; no resampling.
GLOBAL renaming alone is an invariance of the unknown-q class, so is NOT an
informative null. Controls are retrospective sensitivities, not p-values.

Seed2026102722; modes add10000*index. Plant generation adds100+i; gate fit
adds200+i; sanity50; targetfit500; rawcontrolpermutation base+700+i shared
between modes; controlfit900+i. Maximum8gatefits, and only if gates pass up
to68target/control fits,16million proposals each. No post-hoc family expansion.

Independent checker imports no optimizer: regenerate q/carriers/resources,
decode with explicit coordinate tracking and independently invert forward,
verify all selected/per-temperature keys, scalar scores, seeds/budgets, exact
gates/UNKNOWNs. Validate tiny mechanics independently and preserve hashes of
input/source/code/protocol/model/keys and complete frozen outputs. Nominal key
cost log2(81!)+83log2(L)before carrier/source/model/selection costs. Append ledger
and run python -B verify.py. Complete puzzle recovery remains the full goal.
