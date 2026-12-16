# Interactive inspection, not a new decipherment

An in-conversation comparison now exposes all nine full corpus arrays through
panel/start/length controls. Defaults use the three already registered window
examples E2[39:71]/E2[74:106], E4[57:90]/E5[58:91], and
E4[68:102]/W4[71:105]. E1/W1 opening comparison is another preset. These
selections and their overlap are historical descriptive examples, not new
independent discoveries or presumed plaintext equalities. Relevant ledger:
B02, N19, N20; no new cipher-family test or search was run.

Display modes: actual values, base-5 digits, or first-occurrence repetition IDs.
Repetition IDs are arbitrary A,B,... labels, NOT plaintext. Every comparison
computes forward and reverse partial-map consistency directly from selected
ciphertext values. Markers distinguish literal equality, compatible observed
partial bijection, and conflict. A selected cell highlights the same actual
value within each of the two rows. It does not fit a plaintext map.

One inspectable boundary: extending the E2 example from32 to33positions adds
E2[71]=4 paired with E2[106]=54; earlier E2[63]=60 paired with E2[98]=54.
This violates injectivity (two A values share a B image). It is NOT a forward
function conflict, evidence of a key update, or an exclusion of homophones.
The user can extend windows or inspect actual values without accepting any
semantic hypothesis. No automatic scan, scores or optimized alignments exist.

Browser QA: default and all presets, extension, three displays, selected-cell
interaction and explicit collision detail, all 1036 values accessible through
full-panel selections, no runtime errors, and narrow-screen wrapping. Pattern
conflicts are checked by an independent all-pairs equality-relation comparison,
not the visual's forward/reverse map algorithm. comparison-qa.json records the
checked states. Initial browser launch needed the existing installed Chromium
path; initial preview also exposed and corrected an encoding error. Final
desktop/mobile screenshots were inspected. Core verify.py passes unchanged.

The final fragment is the task-owned eyes-comparison.html in the thread's
visualization directory; comparison-preview.html is only a local QA wrapper.
No external messages, source execution, game setting edits or corpus changes.
No new key, mechanism, language, plaintext or solution claim. Corpus/fragment/
QA code/output hashes are recorded in comparison-integrity.json.
