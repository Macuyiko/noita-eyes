# Whole-pair coordinate inference also fails calibration

N299's single-entry pair-key annealing missed known better keys. This test
uses a different update: for each symbol, enumerate every ordered character
pair and commit the best while the other82 pairs remain fixed. Each fit has
four random starts and four sweeps per start. All ordered pairs, including
duplicates, are retained because key ordering can affect tie-selected paths.
The existing pair wins exact ties. This is not a cost-matched comparison with
N299 and does not establish superiority or inferiority of either method.

The language decoder/objective remain unchanged: exact conditional four-gram
Viterbi, followed by a monogram KL prior on that selected path. The KL term is
not optimized jointly during Viterbi. Choices at occurrences remain independent;
no shared deck order, neighboring-reading linkage or repeated-edge consistency
is enforced. This is an omission relaxation, not a complete cipher decoder.

## Preflight correction before recovery evaluation

The original plan used each source book's final10percent at offsets15000/18000.
Finnish preflight failed: that reserve has15548 characters, insufficient for
15000+1036. **No recovery fits or diagnostic accuracies ran.** Initial plan and
runner are preserved with hashes in result.json. Before evaluation, all four
fixtures moved to the final20percent, retaining offsets/seeds/method/budget/
gates. This remains outside the first70percent used for language training.
The original failure is INVALID_SETUP, not a cipher/learner result. No source
or old experiment was edited. No output rejection or resampling occurred.

## Frozen recovery outcome

Fresh unknown C/F/carrier keys generate all nine full1036-cell shapes. Model
alphabets are English37/Finnish40 letters/digits/space hypotheses. The fitter
receives only ciphertext prefixes, language arrays/alphabet and its seed;
true keys, source text and plaintexts are absent from its arguments. Supervisor
code knows fixture truth; no process/human blinding is claimed. Text comes from
fixed known-book positions, not a secret or cross-author evaluation source.

| Plant | Learned pairs: correct reserve /348 | Supplied true pairs /348 |
|---|---:|---:|
| English0 |31 (8.91%)|335 (96.26%)|
| English1 |38 (10.92%)|338 (97.13%)|
| Finnish0 |38 (10.92%)|337 (96.84%)|
| Finnish1 |36 (10.34%)|309 (88.79%)|

All four fits finish all16 sweeps (about69–82seconds each). There are64 sweeps,
5312 card updates and7,885,664 production candidate-pair evaluations, plus one
baseline decode per sweep. The highest688-prefix END-SWEEP score freezes each
key before348-reserve evaluation; full-row future ciphertext context is allowed
in decoding. **All four cases fail the90percent recovery gate. Both languages'
actual Eyes and matched-control fits remain UNRUN.** No budget extension or
extra seeds follow this failure. Model/language families are not excluded.

True-pair diagnostics run after selection and do not initialize or rescue keys.
The same training objective scores the true pair keys about92–272 units better
than the selected fits. Thus known better keys remain missed. Four sweeps do
not prove even final block-local optimality: later card updates can reopen earlier
coordinates. No key uniqueness/global optimum or general nonidentifiability claim.

The Finnish1 true-pair result also limits the earlier promising oracle picture:
correct pair sets plus unconstrained language Viterbi do not reliably recover
every passage. This is not a strict ceiling for other keys or decoders. It
suggests retaining the deck's global constraints in future inference rather
than extending this relaxed learner. The actual Noita mechanism remains unknown.

## Verification and scope

Before recovery fits, twelve3-character-alphabet toy sweeps check all nine
candidate pairs for the active symbol, untouched other keys, tie/monotonicity/
trace/budget behavior and native versus separate Python scoring. Physical
plant encoders roundtrip all1036 cells. A separate audit checks all64 end-sweep
keys' four-gram optimality with backward DP and source-Counter/KL scores, every
5312 update's trace semantics/end state, all selection/decodes/accuracies/oracles,
input/key/code/plan/preserved-initial hashes, and each used source language term
(8471 English/7613 Finnish distinct four-grams). All pass. Full production trial
grids are not independently rescored. Forward tie replay and dense model builder
are shared current helpers; backward optimality and Counter scoring are separate
from the optimizer, using the same audited formulas as N299. No foreign/old
workspace framework dependency or actual cipher fit.

Sole data/corpus.json is loaded/hashchecked unchanged; explicit synthetic inputs
are not substituted for it. All1036 cells/shapes are retained,688 train348 reserve,
first cells ordinary in this hypothesis. Raw coordinates are zero-based,
header-inclusive, half-open. Target and source data were already exposed; no
unseen historical prediction, statistical significance, actual key/plaintext/
language or solution is established.

Result SHA-256: `005ac63ee1690b409f421c85e4813ed626ea3af1788b127d960e0e5a27e9803a`.
Checker SHA-256: `5f8c1cca8ea0713b7cef996a2ad1abaaf455ab79ca815d0ef397bd7da61c8644`.
Exact dependency/source/model/input/key hashes and trace data are in result.json;
check.json binds the audit and helper code. Command:
`uv run --no-project --with numpy==2.3.5 --with numba==0.62.1 python -B experiments/polyphonic_pair_blocks/check.py`.
