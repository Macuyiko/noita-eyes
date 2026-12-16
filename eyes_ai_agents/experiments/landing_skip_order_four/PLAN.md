# Order-dividing-four landing skip

Assume every input permutation has cycles of lengths 1, 2
or 4. For each unordered pair of distinct labels, a single
Boolean indicates whether that pair can be opposite in a
four-cycle. Such a pair cannot be a first landing in either
direction in any code: a second landing on the same ordered
pair would collide with a first landing. Every nonreturn
observation therefore skips exactly when its unordered pair
is marked opposite. For each label use a separate Boolean
for existence of a fixed point. A return uses that fixed
point if it exists, otherwise a transposition. Check these
implications on exhaustive small two-code books.

Generate two full 83-label controls using four rows of 21
and offsets (u,u,-u,-u). Remove the first label. For each
interrupted cycle, use three fixed points in the 17-input
control, and a fixed point on row B plus a transposition
between rows C and D in the 21-input control. Use seeds
969017 and 969021 to conjugate labels and draw inputs per
tied coordinate class. Retain the actual lengths and
raw[0:3] initialization. Require full replay, global
unambiguity and both controls' actual mode assignments
to pass all constraints.

Use a shared Boolean table for all observations. Merge
same-input groups from the selected policy, then transitively
merge any groups requiring the same directed edge. Close
open three-edge paths as four-cycles. Reject inconsistent
partial permutations, invalid cycle lengths and endpoint
bits contradicting any forced edge or two-step landing.
Learn only clauses whose mode assignments imply a concrete
partial-map contradiction. This is a necessary projection.

Test each positive control with all 93 ties before testing
the Eyes. Test Eyes with no ties, then all 93 separately
with the pair {25,45} ordinary and skipping. Use up to 256
proposals and 30 seconds per case with incremental
5,000-conflict solve slices. Exhaustion is UNKNOWN. For
any exclusion check every learned clause and a SAT proof.
Independently audit a passing model by rebuilding components
and checking its partial permutations. Neither a pass nor
a known control recovers the complete Eyes codebook.

All data are exposed. Coordinates are zero-based,
header-inclusive and half-open. Archive exact input, key,
mode, proof and audit hashes. No held-out test or language
model.
