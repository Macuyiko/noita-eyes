# N52 — stationary overlapping-block dictionary, any block length >=2

## Model and question (before target calculations)

Try a genuinely different family, not a longer N50 search or a nearby deck
variant. Each observed raw symbol c has one shared fixed ordered plaintext
block V(c) of length k>=2. Each ciphertext step advances ONE plaintext symbol:
consecutive blocks overlap in k-1 symbols. All nine panels use the same
dictionary, ordinary first cells, no panel/position key, variable block lengths,
transposition, nulls or exceptions. The plaintext alphabet is unrestricted.
This is a hypothesis, not evidence that the Eyes encode n-grams. Ordinary
nonoverlapping digraph substitution/Playfair, stateful ciphers, and dictionaries
over pairs of ciphertext symbols are NOT this model.

Allow distinct raw labels to have identical blocks (homophony). Ask whether
ANY nonconstant latent plaintext is possible. Injective block dictionaries are
a separate stronger restriction; do not silently assume them.

For k2 introduce nodes (c,0),(c,1). Every observed adjacent raw pair x,y imposes
(x,1)=(y,0). Connected components are forced equality classes. If all endpoints
for every observed label form ONE component, all assigned bigrams are (a,a).
For any k>2 each neighboring slot pair j,j+1 has the SAME equality graph;
connectedness therefore forces every slot of every V(c) to the SAME a. This
proves constant-only plaintext for every fixed k>=2 without enumerating k.
If there is more than one component, report UNKNOWN for that all-k claim.
Do not choose a different dictionary/stride/header policy after evaluation.

An injective dictionary with at least two observed labels is impossible in the
one-component case. With homophones, constant plaintext remains compatible;
do NOT call the entire homophonic family UNSAT. No particular language is used.

## Split, exposure and controls

Load ALL1036symbols solely from unchanged data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Positions zero-based/header-inclusive/half-open. Training is first floor(2n/3)
per panel (688cells); only within-training adjacent pairs enter the certificate.
All83labels must actually occur in training before a full-alphabet conclusion.
Suffix348cells are already historically exposed, not a blind holdout. Freeze
the training equality partition, then count suffix/boundary edges outside the
training set, without refitting. If one component already holds these edges
are logical consequences, NOT independently distinguishing predictions.

Apply the identical deterministic test to the unchanged16N44 raw controls:
preserve each panel's equality pattern, labeled split histograms, no-doubles
and N15known copy/context values. Regenerate using their exact N44 seeds,
record permutations/control hashes and verify against original N44 metadata.
Controls may collapse too: no first-place rank/p-value or positive mechanism
signal is claimed from a shared rejection. Also16global label renamings of the
target, invariance checks only, not independent replications.

## Calibration and finite budget before Noita inference

No optimizer, backtracking search, key-selection budget, language scoring,
download or solver call. Process every permitted transition once in input order
with a disjoint-set equality closure, retaining exactly the first edges that
merge components as an acyclic, source-grounded certificate forest. Extra
constraints test equality only; zero retained merge edges after convergence.

Seed(role,i)=first4SHA256bytes big-endian of N52|2026102952|role|i, masked31bits.

1. Exhaust ALL256pairs of length4binary raw panels, k2and3. Enumerate ALL binary
   assignments to the two labels' kslots, including noninjective dictionaries.
   Compare every equality graph's semantic compatibility, constant-only result
   and injective feasibility with the literal overlap oracle. Labels absent
   from input are excluded from graph claims; no cross-panel adjacency.
2. Twelve fresh full-shape positive plants: i0..3 use k2/alphabet9, i4..7 k3/
   alphabet4, i8..11 k4/alphabet3. Random(seed('plant',i)): first random permutation
   of all alphabet^k lexicographic codewords' raw labels; then nine independent
   uniform latent strings of lengths n+k-1 (canonical output n) in panel order.
   No resampling, coverage replacement or key hint. Infer ALLk-slot equalities
   from raw prefixes ONLY, recover code blocks/latent text up to global character
   renaming and freeze before suffix. Require exact true equivalence partition
   on observed training nodes AND exact suffix latent symbols modulo the frozen
   map for ALL12. If coverage/gate fails preserve it and run zero target/controls.
   These plants test structural recovery, not language/meaning recovery.
3. Sixteen planted global label renamings (plant0, seed('plant-rename',i)) must
   transport the learned equivalence partition exactly.64random binary panel
   pairs (seed('theorem',i), lengths8/9) validate the all-k connectedness lift for
   k2..6. An antecedent that fails is not counted as a theorem confirmation.
4. Negative fixtures reject a wrong source coordinate/value, missing merge edge,
   duplicate/cyclic merge edge, incorrect partition and false nonconstant quote
   of a connected graph. Include a two-singleton-panel case to ensure no panel
   joins are added. Exact fixture count is recorded, not implied by a gate name.

Before target work, independently audit all plants/oracles/forest certificates
with an adjacency-list reachability algorithm and literal block overlaps, not
the producer's union-find. A checker may read producer files but imports no
producer logic. Keep exact raw/input/key/plaintext/code/protocol hashes.

## Deliverables and limits

Retain preflight and result JSON, source-grounded forest and partition, explicit
training/suffix counts, every gate/control/UNKNOWN and independent audit. Append
one scoped ledger record, update only reviewed ledger manifest hash, run
python -B verify.py. No previous report is altered and N51's exhausted external
source budget is not reopened.

This test may exclude one alternative stationary construction or find it
underdetermined; neither is a solution. Historical mechanism/key, meaningful
all-nine-panel plaintext and independently distinguishing validation remain the
unchanged full goal. No baseline pass/constant-only witness completes it.
