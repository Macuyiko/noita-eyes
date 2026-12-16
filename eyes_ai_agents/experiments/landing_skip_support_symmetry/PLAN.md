# Recover translation codebooks from unlabeled support symmetry

Given only the first-landing table, identify a directed 83-cycle
automorphism. Iterate that cycle from label 0 to obtain the ring.
Use the outgoing row at 0 to recover the translation offsets.
Check global unique decoding and replay full emissions and all 93
proposed ties using the recovered maps. Do not give the search the
planted ring, codes, labeling or observed triples.

Test both true N942 support tables first, each with a degree- and
loop-preserving two-by-two switch for comparison. Pick the first
valid switch lexicographically without looking at its outcome.
Require full recovery on both true supports before inspecting the
two N964 refitted Eyes tables. For coverage also inspect the two
N963 Eyes supports and the two refitted controls. The first test
compares outgoing and incoming neighborhood counts under directed
color refinement. A nonuniform invariant excludes an 83-cycle.
If refinement rooted at 0 becomes discrete, compare it against
all candidate roots and verify every resulting permutation.
If refinement is ambiguous, use only its necessary rejection
conditions. Compare the automorphisms on small directed graphs
with exhaustive enumeration.

Budget one bounded refinement per root, at most 83 refinement
rounds each. No timed or repeated fitting. The full 1,036-cell
corpus and both controls were previously exposed. There is no
held-out prediction claim. A rejection applies to the fixed table,
and a recovery applies to the supplied table and replay only.
Record exact source, support, ring and code hashes and use
zero-based, header-inclusive, half-open coordinates.

The first run stopped at the first planted table because one
root left indistinguishable labels. No Eyes table was inspected.
For an ambiguous single root, distinguish 0 and 1 separately.
If this refinement is discrete, compare it with the ordered
anchors (1,b) for each b distinct from 1. Any 83-cycle generates
a power sending 0 to 1, so this exhausts the needed candidates.
The cap is 83 rounds per candidate as before. With an ambiguous
second root, leave recovery unresolved. Apply this rule to
both controls and all eligible tables.
