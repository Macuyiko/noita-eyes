# Exact local repair works on the two exposed planted Naugam keys

N806 is a diagnostic, not an Eyes fit. Fixed p83,D33,S8,K41, common initial
deck, raw0 external, no plaintext equalities. The full1036-cell corpus was
loaded. Two reused, previously exposed N805 synthetic sources805000/1 preserve
the full payload's shared-prefix topology. Fit817 prefix cells per panel;
reserve210 cells. Prefix repeats receive their panel multiplicity, not an
independence interpretation. No language is supplied or inferred.

For each candidate, decode even illegal heads, then count training heads>=41.
Each descent step exhausts all3403 initial-deck transpositions, takes the first
minimum in lexicographic slot-pair order, and requires strict improvement.
This is an exact-neighbourhood diagnostic of N503's already-used illegal-read
score, not a new objective or another random-start annealing experiment.

Both sources have strictly positive score at every single-transposition
neighbour of the planted key: minima3/4, median22/22, maxima63/75 bad reads.
The128 uniform random-deck scores have medians412.5/411.5 out of817 reads.
Random scores alone do not measure key-space entropy or target likelihood.

Two disjoint-pair perturbations at each distance1,2,4,8 per source were repaired
to the **exact original key in the minimum possible number of swaps**, all
16 trials. The frozen keys consequently predict all210 reserved cells per
trial and reproduce the source input heads, with no input renaming.
This demonstrates a usable local gradient on these two artificial keys.
It is not sixteen independent cipher replications, a blind-source test, or
evidence that an Eyes key lies near an available candidate.

The four distance16 starts and four random starts were still improving at the
frozen eight-step cap. Their terminal training scores were92..126 and257..281,
respectively; reserved illegal reads42..60 and97..117. **Eight swaps cannot
restore a key sixteen disjoint swaps away.** Thus their non-recovery does not
locate a basin boundary, demonstrate a local minimum, or compare converged
random-start recovery with near-key recovery. No trial hit a positive-score
local minimum within the registered budget. Do not silently extend these runs
or present the eight-step control as a sufficient global-recovery budget.

The useful conclusion is limited but constructive: once a sufficiently close
key estimate exists, exact swap repair can recover planted keys. Whether this
helps from an uninformed start remains unresolved. A separate fresh-source
test with enough steps to reach a local minimum would answer that question;
this experiment did not run it. The Eyes were not optimized here.

Producer elapsed15.818 seconds (NumPy2.3.4). The producer compares all6806
single-swap scores and256 random scores with literal rotating-deck physics;
the independent standard-library checker rechecks all6806 single-swap scores,
all saved path scores/transpositions, reserve legality and source-head replay.
Audit PASS. Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Source-file/train/code/key hashes are in result.json; result/checker hashes in
audit.json. Raw coordinates zero-based/header-inclusive/half-open, with raw0
explicitly omitted from the payload. UNKNOWN/exclusion claims: none.
