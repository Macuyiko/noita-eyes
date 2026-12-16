# Fixed native-column reading: calibrated, no plaintext lead

Reading DOWN the26native trigram columns, then across, did not reveal coherent
English or Finnish under a shared static83symbol-to-character map. All1036
symbols, including every first cell, were retained. This tests one explicit
reading plus static homophony, not every vertical or transposition cipher.

The route has no fitted key: raw index26*r+c, column c0..25 before row r,
omitting nonexistent cells in the ragged last row. Width26comes from the
independently reconstructed native display format N283, but is no proof of
intended reading. Trigram grouping itself was not changed. EN63/FI69profiles
retain upper/lowercase, digits and space. No plaintext/alphabet/language is
established. Original/native glyph rows remain untouched.

## Recovery and actual outcomes

| Amended fresh calibration | Reserved348character accuracy |
|---|---:|
|EN0|343/348=98.56%|
|EN1|340/348=97.70%|
|FI0|339/348=97.41%|
|FI1|339/348=97.41%|

ALL four passed the90percent gate before ANY actual/control fit. Fresh random
carrier maps use83slots, inverse-route plaintext into raw positions, then
avoid adjacent repeated raw carriers without source filtering or retries.
Sources are repeatedly exposed known books, not blind source identification.
Language tables train on their first70percent; plants use reserved last20percent.

Every actual/control fit completed eight250000proposal starts. Highest decoded
prefix688character score selects the static map;348decoded reserve characters
use the unchanged map. No ngram crosses a panel or split. The route remixes raw
coordinates, so this is retrospective validation, not an untouched raw holdout.

| Profile | Actual prefix | Control prefix | Actual reserve | Control reserve |
|---|---:|---:|---:|---:|
|EN63|-2218.203|-2266.133|-1883.775|-1718.438|
|FI69|-2001.910|-2030.073|-1493.016|-1536.884|

All four complete1036character actual/control readings are incoherent; see
REVIEW.md. Scores and isolated word-like fragments are not plaintext. One
control provides no p-value or significance distribution. No new maps/routes
were selected after inspecting reserve scores or outputs.

The control applies one seed326100column permutation COMMON to all nine
panels. Every vertical column string, full per-panel numeric histogram and
within-column copy remains intact; only column concatenation order changes.
This preserves the column context that could explain a score. It does not
preserve every canonical horizontal window or routed train/reserve histogram;
those properties are not claimed. Actual/control receive identical fitting
and selection budgets. No general transposition/cipher/language exclusion.

## Preserve the invalid first setup, not a retroactive gate pass

The original fixed31000/34000source offsets exceeded the Finnish reserve
length31096. That run completed only two English fits, then failed during
Finnish fixture creation; no target/control fit had run. Source-length checking
was an avoidable setup error, not a Finnish solver failure. Initial code and
partial result are preserved in run.offset_initial.py/result.offset_initial.json.
The original incomplete setup is not declared to have passed its frozen gate.

AMENDMENT.md was written BEFORE replacement excerpt inspection or target fits.
It explicitly supersedes the original no-offset-replacement rule for one new
calibration generation. A single source-length-only rule, for BOTH languages
and BOTH indices, sets starts at one-third/two-thirds of the eligible reserve
start range. EN35505/71010, FI10020/20040. All four plants use fresh crypto/fit
seeds; neither old English success counts toward the new gate. No actual
reading, objective, alphabet, optimizer, split or control changed. No retries
if a new recovery failed. This is a prospective invalid-setup repair, not
best-of-old-and-new source selection or rewriting a failed model after target.

Combined original+amended budget:10fits/80starts/20million nominal proposals.
The two original English outputs are also audited and retained. The amended
generation itself uses the originally budgeted8fits/64starts/16million.
No timeout, source coverage filtering, carrier resampling or extra starts.

## Independent checks and limits

check.py imports no producer. A padded MATRIX transpose with holes reproduces
every raw-index route, vs the runner's index-loop order.157length roundtrips
retain every cell. Independent source normalization reproduces both exposed
source texts; plant source slices, inverse routes, exact mappings, no raw
doubles, key/input/source hashes and all six old/new calibration accuracies
pass. Scalar Counter scores verify every selected mapping, full decoded text,
prefix/reserve score and restart selection. All four actual/control fits and
control column contents are checked. All dependencies, amendment, native-format
reference, original setup and corpus hashes match. Language-table construction
is shared; nonselected restart keys/proposals were not independently audited.

The first checker used a forward-slash literal to recognize the archived runner
in Windows backslash dependency keys; it compared the CURRENT runner instead.
It stopped at this archive-path check after checking actual fits. Preserved in
check.path_initial.py. Path-object comparison fixes only that selector. Actual
archive bytes match their original hash; no source, fit or result was changed.
The corrected checker completes normally and audits all10fits.

Raw coordinates remain zero-based/header-inclusive/half-open; per-panel column-
route positions are separately named zero-based/half-open. result.json stores
the full raw-index maps. Sole full data/corpus.json1036cells unchanged. All
actual data/source texts were exposed beforehand. No semantic prediction,
authenticated historical key, cipher identification or solved-puzzle claim.

Result SHA256:8ab7e4c07017b129cf7abb0d34476db151bf509bc4c502cd720660d8a4df70c9.
Exact input/key/model/code/amendment hashes:result.json; independent receipt:
check.json. Reproduce with cached numpy2.3.5/numba0.62.1 using uv Python-Xutf8-B.
Reproduction overwrites the amended result only, not the archived initial run.

Decision: park this exact26column+static-homophony reading. Do not rescue it
with fitted column keys, snake/mirror/header/profile variants after these
incoherent outputs. The broader puzzle remains unsolved.
