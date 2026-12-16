# N39 — exact selector-diversity bound for pure endpoint moves

## Question and prior exposure

N07/N08/N13/N14 tested language recovery in homophonic endpoint-rank models;
their failures are not exclusions. M01 proves that a repeated card's selector
rank is independent of the initial deck. The read-only historical
`petri/MOVE_TO_FRONT_RECENCY_PROBE.md` uses the same law, but its exclusions
depend on asserted equal-operation alignments. Its companion stride screen
also depends on those alignments. Neither historical report supplies a
ciphertext-only selector-diversity certificate here. No archived code is used.

Test a DISTINCT, narrower deterministic-selector scope without any alignment,
crib, language fit or unknown-key optimization. It can distinguish pure endpoint
movement with a small fixed selector alphabet from models needing more selectors,
homophonic carriers, extra updates or other mechanics. It will not identify the
actual cipher. All target data and the recency identity were already exposed.

## Model and falsifier

Each panel starts with an arbitrary permutation of 83 distinct visible labels.
Every symbol selects a pre-update deck rank, outputs that card, and moves it to
the front. No other movement, extra card, duplicate visible label, silent update,
state-dependent selector mapping or output exception. Include all first symbols.
Allow even DIFFERENT unknown initial decks per panel: the bound does not use a
shared key. A deterministic plaintext alphabet of size at most 30 chooses at
most 30 distinct selector ranks globally, in any positions, not necessarily
contiguous. This cardinality cap is a hypothesis, not an established language.

For a repeat at t, let u be the immediately previous occurrence of its card in
the same panel. Its rank is exactly the number of distinct raw labels in
[u+1:t). Let R be the set of all such forced ranks. Every compatible key uses
at least |R| selectors. If training |R|>30, EXCLUDE ONLY this cap/model scope,
with a source-grounded certificate of 31 distinct forced ranks. Otherwise
UNKNOWN_NECESSARY_BOUND, never a compatibility witness. No key search follows.

Move-to-back is covered by reversal/complement: forced rank 82-D and the same
number of distinct selectors. It is not an independent replication. Homophonic
rank-to-character maps may use more than 30 selectors and are NOT excluded by
this result, whatever the target count. No plaintext equality hypothesis enters.

## Input, split, work and controls

Sole analysis corpus: data/corpus.json, all nine panels/1,036 cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates zero-based/header-inclusive/half-open. Training is each panel's
first floor(2*n/3) cells, 688 total. Derive repeats causally. Freeze cap 30 and
the training decision before reporting the full count; suffix histories retain
their observed prefix. Full counts are descriptive diagnostics, not a new gate
or blind prediction. Record null key and exact code/input/protocol hashes.

One linear scan per panel for previous occurrences and one distinct-set slice
per repeat. No stochastic optimizer, hyperparameter sweep, fit or timeout.
For a failed cap retain the first 31 new distinct ranks encountered in training
panel/position order, with previous occurrence, complete intervening labels and
coordinates. Record every forced rank and all first-occurrence masks as well.

32 full-target global raw-label permutations, Random(2026102839+400+i), preserve
all equality/copy/repeat/overlap structure. Apply the identical complete pipeline;
the bound and decision must be invariant. These are invariance controls, not
statistical nulls or discovery p-values. The cap is not refitted on controls.

## Calibration before target computation

Seed 2026102839; fresh independent streams with the offsets below. No resampling.

1. Enumerate every length-5 stream over 4 labels and all 24 initial decks:
   24,576 full deck decodes. Repeated ranks must equal the recency formula;
   their distinct count must lower-bound each complete rank-stream support.
   Check move-back from the reversed initial deck at every cell. Enumerate
   minimum support over all keys per stream; necessary-bound survivors can
   still have no key at that cap and must remain UNKNOWN, not compatible.
2. Random(base+100): 64 degree-17 fixtures, 3 independent random initial decks
   and 3 length-60 raw streams per fixture. Compare literal deck ranks, causal
   recency and reversal/complement at every cell, including adjacent repeats.
3. Full positives, Random(base+200+i), 16 fixtures at canonical lengths and
   degree83. One shared random initial deck; selector set [82] plus 29 sampled
   ranks from 1..81; draw every selector uniformly from that set. Bound must
   never exceed 30 on train or full. Record actual full raw/selector coverage;
   no full-key identifiability or all83coverage gate is asserted.
4. Eight exact boundary pairs, Random(base+300+i), degree83/random initial
   deck. For cap k=30 or31, encrypt selectors [k]*(k+1)+[1,2,...,k]. The warmup
   sees all k+1 active cards exactly once; every later card repeats. Require
   exact forced support {1,...,k}, and opposite cap30 decisions for the pair.
   No adjacent doubles or optional headers. These are 61/63-cell boundary
   fixtures, explicitly not substitutions for the canonical analysis corpus.

Any mismatch stops before target evaluation and is a code/gate failure, not a
cipher exclusion. Recovery here means exact known selector recovery on EVERY
repeated cell in these plants, not recovery of an unknown initial deck or text.

## Independent validation and scope

Producer: previous-index dictionary plus intervening-label sets. Checker imports
no producer; use a move-to-front list of previously seen labels, with a sentinel
for unseen cards. Independently regenerate all fixtures and use literal deck
decoding for rank/support/reversal checks. Reconstruct each target certificate
from original coordinates with a separate backwards previous-occurrence search;
verify 31 distinct selectors and every source interval. Recheck all 32 target
renamings and hashes. No claimed exclusion before that audit passes.

Read-only historical reference hashes are recorded for provenance, not treated
as correctness dependencies. Keep baseline files unchanged apart from the new
ledger record/reviewed ledger manifest hash. Run python -B verify.py afterward.

The full goal still requires the historical mechanism/key, meaningful complete
nine-panel plaintext and independently distinguishing replay/predictions. A
selector bound, even an exact exclusion, is not any of those deliverables.
