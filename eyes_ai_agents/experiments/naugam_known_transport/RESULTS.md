# Exact transport leaves three frozen opening profiles unresolved

Six of N904's ten complete-layout aliases fail at the first uncribbed read.
Four aliases, representing three used-head profiles, survive this necessary
test. No new words, alphabet changes, offset tuning or key fitting occurred.
This is NOT recovered plaintext or full-corpus compatibility.

| Profile | Layout index | D | Right S | K | Outcome | E1raw13 |
|---|---|---:|---:|---:|---|---|
| 1 | 1 | 23 | 74 | 37 | REJECTED | needs head43 |
| 3 | 3 | 23 | 74 | 37 | REJECTED | needs head53 |
| 5 | 5 | 49 | 72 | 31 | REJECTED | needs head51 |
| 7 | 0 | 71 | 37 | 37 | UNRESOLVED | conditional 'h' |
| 7 | 6 | 71 | 37 | 31 | UNRESOLVED | conditional 'h' |
| 8 | 1 | 15 | 37 | 37 | UNRESOLVED | conditional '7' |
| 9 | 2 | 25 | 37 | 37 | REJECTED | needs head44 |
| 10 | 3 | 15 | 37 | 37 | REJECTED | needs head44 |
| 11 | 4 | 61 | 37 | 37 | UNRESOLVED | conditional '7' |
| 13 | 7 | 25 | 37 | 63 | REJECTED | needs head70 |

All candidates guessed A3`this is the ` through raw12. Observed E1/W1/E2
raw13=62repeats raw4. Once a card is emitted at a guessed head, every
subsequent guessed position permutation fixes that card's position. The
next observed repeat forces a head; out-of-window heads are impossible.
This proof requires no initial deck, nonce framing, B6guess or other panel.
Each of the six rejections has an independent small physical-array witness
in audit.json. N905profile5requires head51, agreeing with its separate proof.

Survivors p7D71S37(layout0/K37or layout6/K31), p8D15S37(layout1/K37),
p11D61S37(layout4/K37) force one additional A3head, interpreted respectively
as `h`, `7`, `7` under their HYPOTHESIZED charts. These are conditional
consequences, not grounds to complete a word or promote a candidate for
looking English. A3raw14=32is unseen in the tracked prefix, so transport
stops there. B6panels are treated with the same rule and stop at their own
first unseen card. All four extended nine-panel prefix witnesses replay.

The complete listed survivor alphabets permit ciphertext doubles; actual
plaintext could still avoid the input bigrams producing them. Universal
no-doubles was NOT a filter here, and its sufficient rule is not an
established property of the puzzle. Remaining aliases must not be discarded
merely for allowing doubles. Unknown-frontier stops are not exclusions.

Calibration: ALL75000local transport cases (ALL120five-card roots x5heads
x5trackedcards x5D x5S) agree with independent full-array updates. Complete
N905source1036true inputs checked by transport and independently encrypted.
Independent audit checks every observed repeat in every known/forced word,
the next-read rejection certificates, true unknown-card boundaries and all
surviving extended prefix keys. No solver, new seeds or raw-key recovery
claim. Runtime0.538s<30s budget. No selection changes/retries.

Full sole data/corpus.json1036 retained; all actual data previously exposed.
This is retrospective inference under fitted hypotheses, no blind forecast,
statistical score, language identification or solution. Corpus/key/code/
prior results hashes in result.json/audit.json. Coordinates raw0based,
header-inclusive, half-open. Other guessed-word/alphabet/mechanism scopes
remain untouched. Root ambiguity from N904persists after these forced reads.

Commands: uv.exe run --no-project python -B
experiments/naugam_known_transport/run.py, check.py, report.py.
