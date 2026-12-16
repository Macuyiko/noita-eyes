# N371 — complete dictionary-word blocks still fail recovery

Fresh two-orientation homophonic plants recover51/348 and59/348 reserved
characters (14.7%,17.0%), below the frozen314/348 admission threshold. Actual
Eyes and control fits are UNRUN_GATE. Known true keys score substantially
better than selected candidates, so these results are search failures, not
exclusions of the orientation model, a language, or a plaintext interpretation.

| Plant | Seen training types /166 | Reserved chars | True training score | Selected |
|---|---:|---:|---:|---:|
|371001|159|51/348|-2106.050547|-3345.907978|
|371002|157|59/348|-2040.140847|-3349.385378|

The model, language resource and objective are exactly N370: two independent
shared homophonic maps selected by observed triangle orientation,166 types,
English37 lowercase/digits/space, raw[0] external, N369 quad+KL plus lexical
word/spelling mixture. No assumed repeated plaintext or added cipher variants.
All1036 raw cells remain present,9external+1027outputs;679training and348reserved.
Raw coordinates zero-based/header-inclusive/half-open; type2*raw+(rawindex mod2).
Physical orientation labels are observed; their cipher role remains hypothetical.

The new move enumerates the entire source dictionary of a chosen word length
for a selected span, evaluates its full shared-key consequences, and samples
among consistent assignments plus the current no-op. Repeated types must agree;
different types may merge. Keys identical to no-op are counted once. This is
complete only over that restricted dictionary candidate set, not all strings,
all keys, or a full posterior conditional. All evaluated valid candidates are
eligible for best-key retention, including those not sampled as current state.
That candidate selection cost is included in the recorded work.

Both8-start fits finish. Each start16sweeps,200000 local reassignment/swap calls
and144 dictionary-word blocks. Overall:3,200,000local calls;2304word blocks;
1,261,637 dictionary candidate slots,1,118,685 scored,142,921 inconsistent,
31 duplicate no-ops;4,318,685 objective evaluations excluding initial states.
311 word blocks select a changed state. No timeout, retry, cleanup, parameter
change or budget increase. Different keys and evaluation work than N370 mean
the numerical accuracies are not a controlled causal performance comparison.

The unchanged source passages are natural prose at final20% offsets33000/36000,
same exposed resource/author, with fresh keys/carriers371001/2 and no coverage
conditioning, resampling or replacement. True-key scores were inspected only
after selected keys were frozen. Neither the source nor a true key is given
to inference. Character accuracy does not imply recovery of unused key entries;
here accuracy is insufficient even for the admission gate.

The exact N370 phase-aware protected-path control is reused with pinned files
and prior audit, no new draw:363changes, preserved perpanel/split orientation
histograms/bigrams plus raw counts/bigrams/copies/endpoints/repeat4gram
multiplicities. The new checker rechecks phase histogram/transition invariants
and binds the previous full atom/path audit. It does not claim a fresh independent
control or statistical null. This control remained unfitted; no target/control
score or significance claim exists.

Before fits, two complete compiled word-candidate vectors are compared with
literal scalar rescoring:78 finite scores including no-ops,67 inconsistent
choices and1 duplicate no-op. These tests exercise the compiled assignment path,
including type merges and repeated-type conflicts. The independent checker
imports no producer/optimizer, reconstructs Counter character and lexical scores,
source/key/alias/carrier seeds and2072 full fixture raw cells; verifies all288
best/final/sweep maps and scalar scores, training selection within1e-6, freezes,
complete synthetic outputs, accuracy, counters and gate. It does not replay all
random word blocks or prove optimality over unlogged candidates/global keys.

Producer session19942 and checker exited0/PASS. Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Result SHA256:
`30a3a0da9987e7b74eca8d901142c96e033faf65c6d9f95e6718037cb2d91e24`.
Exact input/key/resource/plan/code/control/helper hashes are in result.json and
check.json. All data were previously exposed; no blind prediction, historical
key or plaintext was obtained. No old workspace dependency. Puzzle unsolved.

Park this word-local search. The candidate ranking improvement does not earn
an Eyes fit, a larger vocabulary/phrase/budget sweep, or a repaired gate. A
further attempt needs independently justified recovery information or a method
that addresses broader key-group coordination, with fresh calibration.
