# Two-category rotor: no Eyes key, planted prefix key fails reserve

No Eyes plaintext recovered. One frozen speculative two-update-category model
was tested directly, without equal-plaintext alignment hypotheses. Native Z3
reported UNSAT for the actual679-cell prefix and the matched control. Those
native searches are not independently proof-certified here, and this report
does not promote them to a broad cipher exclusion.

The model has arbitrary shared initial83-card order and37distinct read heads:
36letter/digit heads1,3,...,71 plus space82. Read BEFORE updating. Nonspace
rotates the deck left1; space swaps positions81/82. Raw0external metadata,
reset before raw1. Unknown nonspace character-head bijection; space fixed.
This construction is a hypothesis, with no creator connection or identified
group for Noita. It is different from fixed-top GAK/N335, N305's20-element
toy, and N312's38-input intransitive construction.

The83-cycle and adjacent swap generate S83: conjugating the swap by powers
of the cycle yields every neighboring transposition of the cycle. All83
output labels can be covered by83repetitions of one nonspace input. The
construction guarantees no adjacent repeated output for ANYinput pair:
inverse image of an input's own head under its update is outside the read-head
set. These mechanical facts make it a coherent candidate, not Eyes evidence.

Finite7-bit position variables, no array theory/quantifiers, encode all679
training cells simultaneously. Identical ciphertext prefixes share state.
Each profile received90s timeout/2048MB/seed336/one witness, without hints,
restarts or optimizer selection. Parent240s watchdog did not trigger; all
workers exited0and were reaped. Exact saved formulas and hashes retained.

| Profile | Native result | Solver seconds | Process seconds |
|---|---|---:|---:|
|Fresh known-prose/random-key diagnostic|SAT prefix witness|80.932|87.049|
|Actual|UNSAT, uncertified native search|13.087|18.662|
|Pinned N242 control|UNSAT, uncertified native search|42.485|48.053|

The fresh diagnostic was explicitly NOTan admission gate. The actual/control
jobs were exploratory from the original prospective PLAN, not a changed policy
after a failed calibration. The solver saw only ciphertext prefixes/specification,
not source plaintext, true deck, character map, seed or reserve. No alternate
key/model was selected after seeing prediction failures.

## Prefix compatibility did not recover a predictive key

The returned diagnostic initial-position key matches66of83true coordinates,
and independently replays ALL679prefix cells. It is a genuine compatible
prefix witness. Its key was frozen before any suffix decoding.

Only this SATprofile received the planned head-character fit:8x250000swaps,
unknown36-character bijection, spacefixed, unchanged N06 English37 Markov4/KL
objective. All8restart maps/scores saved; highest prefix score frozen before
full replay. Actual/control produced no SATkey and no head fits/text outputs.

Every diagnostic panel fails at an invalid read head in its reserved suffix:

|Panel|First invalid raw position|Head|
|---|---:|---:|
|E1|78|54|
|W1|90|73|
|E2|80|52|
|W2|78|30|
|E3|92|76|
|W3|85|76|
|E4|82|6|
|W4|82|80|
|E5|82|80|

Before these failures61reserve cells mechanically decode;41characters match
the known truth and20are wrong under the frozen head map. The remaining287
reserve cells are UNKNOWN after invalid-head failure, not287wrong characters.
readout.json's reserve_correct=0counts complete panels only (there are none);
it MUSTNOTbe read as zeroof348valid character predictions. The independent
receipt records the61/41/287accounting explicitly. No partial text fragment
was promoted, and invalid symbols were not skipped to manufacture output.

## Verification and scope

Before searches,16tiny n5cases exhaust ALL120initial keys; native key sets
match physical inverse-position decoding. Full83mechanics/no-double/coverage
fixtures pass. Independent check.py imports no producer, reconstructs those
tiny full key sets, source normalization/random deck/head map and all1027
known-source body emissions, SATprefix and complete failing reserve replays.
All8head-map candidates/bijections/space lock/scalar scores/selection/freezes,
source/input/key/code/formula hashes and completed worker receipts pass.
Native full-size branch exploration and UNSAT proofs are NOTcertified.
No fixes, resampling, timeouts or budget/model changes after evaluation.

All1036sole data/corpus.json cells loaded unchanged;1027body modeled,
raw[1:floor(2*n/3)]679training,348reserve. Raw coordinates0based/header-
inclusive/half-open; head positions are a separately named coordinate system.
All actual data historically exposed; retrospective, not blind prediction.
The control is one unchanged pinned copy/bigram input, not a statistical null,
p-value or independent replication. No S83 mechanism is established for Eyes.

Result SHA25631dfa6f96cffd99261b9055964247d5b7eeb52e22ace61a24becabd353d69622.
Readout SHA2566a720e5af1749b27038e94cfe59e09dab3f9cd6ca97cf5bd42a69f760fce0e0a.
Exact original/fitted key hashes and limitations in check.json.

    uv run --no-project python -X utf8 -B experiments/two_category_rotor/check.py

Decision: no decoding lead; park this construction. Do not retune heads,
swap position, headers, source, letter map or key-selection budget after these
results. Neither general category-driven ciphers nor GAK/XGAK are excluded.
The overall puzzle remains unsolved.
