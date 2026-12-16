# N26 — one-step previous-output omission before homophonic decoding

## Hypothesis, distinction and falsifier

All canonical panels have no adjacent doubles. Test ONE minimal reversible
encoder that makes this obligatory: restore the numeric alphabet at each step,
omit the previous raw output, then choose a rank. This is a hypothesis suggested
by an observation, NOT authenticated authoring evidence. It differs from N07's
persistent move-to-front/back decks and N25's modular sum feedback.

For the first symbol of each panel, use the full alphabet0..82. Thereafter use
the numerically sorted alphabet0..82 with ONLY the previous raw output removed:

    code_0 = raw_0
    code_i = raw_i - int(raw_i > raw_(i-1)), i>0
    plain_i = F(code_i)

One shared83entry character map F; code82 can occur only at a first position.
First symbols are ordinary encoded characters, not IVs or supplied plaintext.
Forward inversion: firstraw=firstcode; laterraw=code+int(code>=previousraw).
Require latercode in0..81; subsequent identical raw outputs are impossible.
Reset means no previous output, NOT initial value0 or a fitted panel parameter.
No unknown ordering, extra state, coefficient, parity, phase, skipped symbol,
header policy, alignment/crib or sign search. Restore the original numeric
order after every emission; do NOT accumulate previous deletions.

The partition is genuinely different from raw/delta83/sum83: edges0->2and1->2
share omission code1 but have different differences and sums; edges2->1and2->0
have different omission codes despite a common previous output. N07history
dependence can be distinguished by two prefixes with the same final pair and
different older symbols. Test actual codec partitions, not just these examples.

Ledger N06/N07/N25does not test this restored-alphabet operation. Relevant
historical inventory retrieval was limited to the mechanism inventory's
encoder-side no-repeat entry; it supplies no validated exclusion, recipe or
plaintext for N26. Do not inherit its unrelated W1/global-isomorph assertions.

## Full data, exposure and fixed inference

data/corpus.json is the sole analysis input; load all1036symbols unchanged,
including all first positions. Coordinates zero-based, header-inclusive,
half-open. Derive complete code streams; previous raw output crosses scoring
boundaries. Fit first floor(2*n/3)cells per panel (688total), freeze the highest
training-scoring map, evaluate348suffix cells. All target data previously
exposed; this is retrospective, not a blind holdout.

Use unchanged N06four EN/FI space/letter resources, first70%language training,
Markov-plus-KL objective,8x250000proposals,15->0.5temperature and80%reassignment/
20%swap. Same fit/selection budget for every plant, target and control.
600second safety timeout per fit is UNKNOWN, not exclusion.83map entries keep
the existing optimizer mechanics; record the potentially unused entry82.

## Recovery gates and structural controls

Preflight all8full1036character passages before ANY fitting: final20%resource
band offsets10500/13500, both frozen. Normalized resources were previously
exposed and modes may share words; no independent-source claim. No unavailable
text/key replacement, truncation or alternate offsets.

Plants: allocate82usable codes0..81 among occurring characters, minimum1each,
then greedily maximize frequency/(count+1), capped at frequency. Shuffle once;
choose uniformly from the corresponding character's pool and invert the codec.
Map entry82is set to0 and unused in these plants; exact full-key recovery is
not a gate or claim. All raw outputs must visit83labels within100carrier
draws, else UNKNOWN_CARRIER, no replacement key/text. Unobserved code carriers
are allowed and recorded, not forced into an unnecessary coverage requirement.
The omission operation itself guarantees no doubles; no per-character repeated-
letter fix or carrier rejection is needed.

Two plants per mode must finish and recover>=90%training AND suffix characters,
beating constants on BOTH splits. Unchanged N06language-sanity test also must
pass. A failed gate forbids target/control fits for that mode and does not
exclude the cipher or language. No extra seeds/budget after a failed gate.

Draw16global raw-label permutations before fitting, preserving ALL literal
copies/equality/isomorph patterns, lengths, histogram shapes, alphabet coverage
and no doubles. Apply BEFORE the codec; use the same draws across languages.
Require each actual derived stream to change and not be absorbed by one global
code relabeling on observed cells; otherwise UNKNOWN_CONTROL, no resampling.
Order reversal may be an invariance except for first-symbol details; these
arbitrary actual draws must pass the direct non-equivalence check. No p-value
or independent-replication interpretation of overlapping windows.

## Budget, independent checks and stop

Base seed2026102725; modes add10000*index; plant/fit100+i; sanity200; target300;
global control permutation400+i; control fit500+i. At most76fits/152million
proposals. No variants of restored order, reset, omission or memory length after
evaluation. Record every failed/incomplete gate, timeout, source/key/code hash,
fit score, frozen complete text and control result. Nominal map cost83log2(L),
excluding source/carrier/recipe/selection costs, is NOT historical key evidence.

Before fitting: exhaustive all distinct pairs/triples on a tiny alphabet;
100full-sized randomized no-double arithmetic/list-deletion/inverse/reset/
prefix checks, invalid-double rejection, codec-partition distinctions and
16actual control invariants/non-equivalences. Independent list-deletion checker
imports no optimizer; regenerate all plant/source/control data and use the
unchanged scalar N06Counter model for frozen keys, all scores, constant
baselines, accuracies, seeds/restart counts/admission and control ranks.

A lead needs coherent COMPLETE messages and a frozen suffix score above ALL16
controls, followed by independently supported historical construction, meaning
and distinguishing predictions. Calibration or a compatible decode is not a
solution. Preserve original results; append ledger and run python -B verify.py.
The actual goal remains full nine-panel mechanism/key/meaningful plaintext
recovery and independent solution validation, not completion of this test.
