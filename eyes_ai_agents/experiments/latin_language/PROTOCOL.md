# N18 — Latin static-map recovery with count- and motif-preserving controls

## Model and source motivation

Keep N06's direct static homophonic map F: raw symbol0..82 -> one character.
No added state, difference transform, cipher alphabet, crib or header exception.
Test only two NEW language hypotheses: Latin letters a..z, with/without space.
Latin is motivated by alchemical subject matter, not established author evidence.
N06 English/Finnish and N17's fixed primitive construction remain unchanged;
this is not an extra substitution layer fitted to N17's unreadable result.

Language resources are from CLTK's Latin Library mirror, pinned commit
76229acaf02efd1964ac32009408a90b6f279758. Select before opening values:
TRAIN: caesar/gall1.txt,caesar/gall2.txt,cicero/off1.txt,cicero/off2.txt.
CALIBRATION ONLY: ovid/ovid.met1.txt,ovid/ovid.met2.txt.
Cache source README/license and exact bytes, URL/Git-blob/SHA256 receipts.
The mirror labels these public-domain Latin texts; it is NOT Noita plaintext
or developer attribution. Do not substitute an English translation. Inspect
small source excerpts for schema/language before fitting; an incorrect source
means UNKNOWN_SOURCE, never silent replacement.

Normalize each FULL source file: UTF8-sig, NFC, lowercase, ASCII a..z only;
space mode maps every other character to a separator and collapses/strips
spaces. No j/i or u/v folding, accent transliteration, stripping chosen lines
or target-dependent preprocessing. Train the same N06 interpolated character
Markov model: unigram+0.5, backoff mass20 at orders2..4; count grams within
source files, never across file boundaries. Same negative monogram KL.
Model training uses all four TRAIN files; Ovid is excluded entirely.

## Recovery, fit and evaluation

Sole analysis corpus data/corpus.json, all1036symbols, no header removal.
Canonical coordinates zero-based, header-inclusive, half-open. For each panel,
fit F on first floor(2*n/3) cells, freeze highest-training-score key before
suffix scoring. Reuse the unchanged N06 map optimizer:8restarts×250000proposals,
temperature15->0.5,80%single-letter reassignment/20%map-entry swap,600second
per-fit safety timeout UNKNOWN. No additional seeds, alphabets, budget, score
or source changes after evaluation. Every admitted target/control fit receives
the SAME two-million-proposal/selection budget. Exact key/source/code/model
hashes and full frozen texts are retained. The target was previously exposed;
internal splits are retrospective, not an untouched historical holdout.

Two fresh cross-AUTHOR recovery gates per mode use normalized Ovid book1 at
offset3000 and book2 at offset6000, each full1036characters divided into the
canonical nine lengths. Preflight every passage length before fitting.
Use N06's frequency-allocated83homophones, at least2for a letter that doubles,
uniform carrier choice except forbidding the previous ciphertext, and at most
100carrier draws to observe all83symbols. Both gates must recover >=90%train
AND frozen-suffix characters, beat constants, and pass true-text-vs-constant/
independent-unigram score sanity checks before any target/control fit. The
fitter sees only ciphertext prefixes, not plaintext/key/source offset. Failure
is capability UNKNOWN, not exclusion of Latin or a cipher.

## Stronger nulls, preserving the structure that could explain a signal

The old per-panel random renaming controls did not preserve every long shared
literal opening. N18 therefore uses a more restrictive conditional null:

1. Pin every N15 fixed-context cell: all maximal cross-panel literal runs>=4,
   all registered relations and the explicit published motifs, including
   disruptions. Use the hash-pinned N15 mask, independently reconstructed at
   audit. No plaintext equality is asserted by it.
2. For each panel, any label occurring in a pinned cell is fixed by its
   renaming permutation (including occurrences elsewhere).
3. Group remaining labels by the ordered pair of their counts in TRAIN and
   SUFFIX of that panel. Uniformly permute labels WITHIN each equal-count
   bucket, independently per panel; no score-based conditioning/retries.

This preserves ALL known literal copies/motif values, the complete within-
panel equality pattern, all within/cross-panel isomorph shapes, no doubles,
and EVERY labeled per-panel TRAIN and SUFFIX histogram. Consequently even
global labeled histograms/alphabet coverage are exact. The monogram score of
any FIXED F is identical between target and controls; the contextual Markov
component is NOT generally invariant. Do not claim monogram preservation is
positive evidence or confuse this with a global renaming of the whole model.

Draw16controls at seeds base+400+i, shared between modes. Before fitting,
record active-label movement, changed-cell counts, and whether the panelwise
permutations can be replaced by one global label permutation on observed
cells. Require every draw to change some cells and NOT be globally equivalent;
otherwise report UNKNOWN_CONTROL_DEGENERACY and stop target fitting. Do not
resample a degenerate draw to make a better test. Verify fixed-F monogram
invariance and at least one constructed fixed-key Markov-score difference.
These are conditional sensitivity controls, not discovery p-values; known
contexts/full histograms were chosen from already exposed data. Overlapping
windows/plant modes are not independent replications.

A positive plaintext lead needs coherent full-panel Latin, frozen suffix
generalization relative to all16same-budget controls, and then separately
evidenced complete replay/meaning. Scores or isolated Latin-looking fragments
do not suffice. No source-text identity is inferred from an n-gram model.

## Verification, budget and stop

Seed2026102717; mode adds10000*mode_index (space then letters); plant adds100+i;
target adds300; fit-control adds500+i; optimizer restart adds its index.
Four planned gate fits; at most2target+32control fits,2million proposals each.
No post-hoc expansion of Latin variants, state layers or sources.

Before fitting: resource/length preflight, direct scalar probability and score
checks, N06 mechanics/cache/best-state tests, and all exact null invariants/
nondegeneracy checks. Independent audit imports no optimizer, regenerates
Latin model/plant sources/carriers/controls, verifies all key/source hashes,
prefix-only selection, frozen texts/accuracies/scores/constants/budgets, and
the stronger null's invariants. Preserve original N15/previous reports.
Append a concise ledger result and run python -B verify.py. No calibration,
negative heuristic result or control rank completes or blocks the full goal.
