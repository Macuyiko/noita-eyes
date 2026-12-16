# Frozen-map return after a short edit

Question: do four already recorded local isomorphisms resume immediately after
a short insertion/deletion at their right boundary? This is a concrete
copy-and-edit hypothesis, not an assertion of equal plaintext.

Input: sole corpus data/corpus.json, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates: zero-based, header-inclusive, half-open. Load all 1036 values.
Seeds (source, start, destination, start, length):
E2,39,E2,74,32; E4,57,E5,58,33; E4,68,W4,71,34;
W1,33,W1,63,33. Previously exposed/selected examples, not blind discoveries
or independent replications. The first three are represented in relations.json;
the fourth is the audited N20 example. All corpus data were previously exposed.

Model: freeze the injective partial substitution from each complete seed.
At its right boundary try no skip, or skip 1, 2, or 3 raw cells on exactly one
side. Seven cases per seed; no map extension, new gap, new starting point,
numeric operation, or plaintext fit. Count consecutive exact predictions using
only source labels already in the frozen map, at most 32 paired cells. Stop at
an unknown source, a wrong predicted destination, panel end, or cap.
An unknown source is not a model contradiction. A wrong prediction falsifies
that specific frozen-map continuation. This does not exclude an evolving map.

Exploratory criterion: a return of at least eight consecutive known-label
predictions warrants looking further; a shorter return does not. This is not a
calibrated significance threshold. No likelihood, p-value, or language claim.
Budget: exactly 28 target cases, one run. No follow-on parameter expansion.

Recovery check: six synthetic copied continuations (1..3 insertions on either
side), frozen from a 30-label seed, must recover all 20 continuation cells at
the supplied gap. Negative fixtures corrupt the first predicted continuation.
Control: same seven-case budget on a single global affine label renaming;
every result must be invariant. This preserves repeats, literal copies,
frequencies up to relabeling, and every seed relation. It is a mechanical
invariance check, NOT a random null or independent negative comparison.

Evaluation is retrospective, outside the fixed seed intervals. Seed/suffix
may overlap within a panel; do not call those independent samples. Record
every case, stop reason, and source-grounded boundary; no selected snippets
as decipherment. Bind input, code, plan, and frozen maps with SHA256.
