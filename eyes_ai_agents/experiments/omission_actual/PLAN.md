# Actual exploratory keyed previous-output omission decoding

Model unchanged from N156: shared unknown order C of83 raw symbols. First
emission uses C; later emissions restore C and delete ONLY the previous raw
output. Decoded rank is q(current)-1[q(previous)<q(current)], with no deletion
at the first cell. A shared83-entry F maps ranks to English letters. First
cells ordinary, no cribs, metadata or time/key schedule. This guarantees no
adjacent raw doubles for legal encodings, but is not established for Noita.

N156's first English-space synthetic pair failed recovery badly. Its frozen
admission gate left actual fitting UNRUN. This NEW experiment deliberately
seeks candidate text with diagnostic calibration, NOT a repair or successful
N156 gate. Reuse its EXACT engine and worker read-only; do not develop another
optimizer or treat a failed search as a cipher/language exclusion.

Sole target data/corpus.json all1036, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Choose ONLY the existing en_letters resource/model, no space/Finnish variants.
Prefix full[0:floor(2*n/3)),688 chars, train score only chooses restart. Decode
reserve348 with the SAME frozen C,F and carry the preceding raw output across
the split. No cross-panel or cross-score-split language ngrams. All target
data exposed; retrospective reserve, not blind discovery.

Exactly3 cases: actual; one new fixed-seed242000 Euler control; retained N156
en_letters_0_original synthetic input (already prepared/exposed, never fitted
in N156, not a fresh plaintext). Same16starts x1000000proposals percase, existing
proposal mix/temperature/initialization unchanged,600s worker check between
restarts plus150s hard parent kill/reap deadline. Fit seeds242101/242201/242301.
No gate: run all available three regardless of diagnostic recovery. No extra
restarts/different objective or letter/order neighborhoods after evaluation.

Control: adapt N233's small path-atom Euler idea, separately within prefix and
reserve. Fix first/last3 edges of each segment and any overlapping repeated4gram
paths; preserve segment directed bigrams/counts/start/end and full exact global
repeated4gram counter. First of32 attempts with>=64 changed cells, no objective
selection. Because full first symbols and segment predecessor boundaries are
fixed, each candidate C,F gives IDENTICAL decoded unigram histograms in each
split for actual/control. No-repeat and known literal-copy contexts retained.
This controls marginal score effects; one Euler control is not an exact null
distribution or a p-value. If unavailable report UNKNOWN control, no relaxation.

Calibration is diagnostic: recheck N156 supplied-input mechanical roundtrip and
its independent saved512-step trace receipt; score all saved keys independently.
The retained synthetic true-key suffix is an accuracy diagnostic only, not an
admission gate. Independent literal-deletion decoding/N06Counter scorer must
verify all saved scores, selected frozen full outputs, control invariants and
input/source/code/key hashes. Unknown/timeout never an exclusion. Coherent text
would need further independent validation; gibberish is not plaintext.
