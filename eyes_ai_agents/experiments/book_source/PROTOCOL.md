# N16 — complete game-book plaintexts under a static homophonic map

## Model and why this is new

N06 found no static homophonic plaintext with a heuristic language optimizer;
it did not exclude that family. H02's old partial source/equality matches did
not identify a plaintext. This test instead asks whether independently sourced
COMPLETE game book/tablet fields yield an exact, globally consistent static
83-symbol-to-character map, with frozen suffix predictions. No prior crib or
merged key supplies any letters. No deck model or new cipher family is fitted.

Public source discovered before inspecting its values: vexx32/noita-data,
commit7b6eca945caa3f2fad7f759142cdd44033d80e5b (March2023 snapshot).
translations/common.csv Git blob538ab36fc2304fd1f9040406acff17c40f30b062,
reported size1,391,047bytes. Pin/download this exact commit/blob and metadata;
never execute foreign code. This hosted extracted-data snapshot is not an
authenticated game executable or proof of original authoring chronology.

Only English localization fields whose KEY contains `book` or `tablet`
(case-insensitive literal substrings) are candidates, including titles if the
filter selects them. No semantic hand-selection after opening the file. The
English column must be explicitly named/identified by the source header;
otherwise stop UNKNOWN_SOURCE_SCHEMA, never silently choose another language.
Other fields/locales are not searched. Empty normalized fields are retained as
ineligible-length records, not silently reclassified. Duplicate texts from
different keys remain traceable copies, not independent observations.

## Exactly six shared preprocessing hypotheses

For each selected full field: NFC, lowercase, HTML entity unescape, replace
literal backslash-n/r/t with their whitespace characters, and remove `<...>`
markup by regex `<[^>]*>`. Then exactly three global modes:

1. letters: keep only ASCII a..z;
2. space: ASCII a..z; every other character is a separator; collapse and strip
   whitespace to a single space;
3. printable: collapse all whitespace to a single space and strip; retain
   punctuation/digits/Unicode characters otherwise.

For each mode test two GLOBAL header policies h=0 or1. Each plaintext field
must have length len(panel)-h exactly; no substrings, clipping, padding,
concatenating fields, translations, per-panel normalization or insertions.
h=0 includes every symbol; h=1 explicitly hypothesizes excluding position0.
The latter can only propose body plaintext, NOT satisfy the full solution
criterion without a separately evidenced treatment of the nine first symbols.
All positions remain canonical zero-based/header-inclusive/half-open; source
offsets for h=1 are explicitly full_position-1.

One F maps each observed raw symbol to ONE character; multiple symbols may
share a character. No inverse-injectivity constraint. The same F and mode/h
apply to all nine panels. Different source keys are assigned to panels;
the nine target lengths are distinct, so length bins already enforce this.

## Fit, falsifier, freeze and evaluate

Sole analysis corpus data/corpus.json, all nine arrays/1,036symbols. Fit using
full positions[h:floor(2*n/3)] per panel only. Full field LENGTH is an allowed
pre-fit structural constraint; source suffix character content cannot be used
to select a field/key. Candidate fit pairs a prefix with the field prefix.
If a repeated ciphertext symbol requires two different characters, reject
with the first exact conflict coordinate; otherwise retain its partial map.

Join retained per-panel candidates under one global F. Fixed panel order
E1,W1,E2,W2,E3,W3,E4,W4,E5; sort source keys lexicographically. A depth-first
search returns the FIRST consistent complete assignment, frozen before any
suffix inspection. At most1,000,000 candidate-join nodes or60seconds per
mode/h/corpus. Exhaustion without a witness is exact INFEASIBLE for this stated
source/model; a cap/timeout is UNKNOWN, never exclusion. A missing per-panel
candidate is an immediate exact exclusion for that hypothesis. No alternate
candidate is chosen based on suffix text. Unobserved F entries stay UNKNOWN.

After freeze, decode full positions[floor(2*n/3):n] and compare against the
assigned complete source field's corresponding suffix. Record every predicted,
wrong and UNKNOWN position. An exact fluent source match is a lead only, not
automatic historical identification; require full-corpus coverage, independent
replay and appropriate controls. Report all six modes, not just the best.
All real target data and old source guesses have been exposed; retrospective
frozen validation, never an untouched historical holdout.

## Recovery/controls before target search

Mechanics gate only, not a language benchmark: eight complete nine-panel random
no-adjacent-repeat ciphertext plants, canonical lengths, shared random F to26
lowercase letters. Condition on observing all83symbols in the training union,
max100 carrier retries, never condition on optimizer success. Plant full source
fields from F plus two same-length random-letter distractors per panel. Sort
distractor keys before true keys so first-choice lookup cannot pass trivially.
Test both h policies; all three normalizers preserve these lowercase synthetic
strings. Require exact recovered prefix map, assigned planted full fields and
all348frozen suffix characters; tiny brute-force oracle must agree on feasible/
infeasible joins, including same-symbol conflicts and non-injective F.

Negative pools use only wrong-length fields and deliberately inconsistent
same-symbol prefixes; exact exclusions must be correctly diagnosed. Synthetic
fixtures are labeled calibration, never replacement analysis data or proof
of natural language recovery. Unit-test normalization/CSV quoted delimiters,
embedded newline/UTF8 handling and full-length checks before search.

After admission run the exact same six hypotheses on the real corpus and
eight per-panel-renaming controls with the N06 policy: fix every label appearing
in E1[1:25] plus66and5; randomly permute other labels independently per panel.
These preserve all panel equality patterns, registered per-panel isomorphs,
no-doubles and openings, but not all cross-panel literal copies. Individual
panel rejection counts are invariant under renaming; controls test global
joins/suffix fit, not a misleading p-value for those local contradictions.
If local contradictions reject real AND controls, report that lack of
discrimination explicitly. Same sources, normalizers, lexicographic selection
and node/time budgets; no language scores, hidden hyperparameter fitting or
best-looking source fragments. Counts are not discovery p-values.

Seed2026102715. Plant i uses base+100+i; control i base+400+i. Source fields
are fixed before candidate evaluation. Independent checker imports no fitter,
parses the CSV independently, recomputes every local conflict and any joined
map, regenerates plants/controls, verifies selected-source/key hashes and all
frozen predictions. Exact source/input/code/protocol/config hashes and first
rejection coordinates go in results/ledger. Stop after this bounded source
test and audit; do not expand fields/normalizations after seeing outcomes.
Run python -B verify.py before baseline claims. No exclusion of arbitrary
English/Finnish plaintexts, dynamic ciphers, other texts or other headers.
