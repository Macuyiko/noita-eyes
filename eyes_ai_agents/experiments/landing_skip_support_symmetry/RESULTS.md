# Recovering codebooks from first-landing table symmetry

Both planted 42-input codebooks were recovered from their true
first-landing tables alone in under a quarter second apiece.
The search saw no plant ring, offsets, ciphertext or ties. The
recovered maps equal the planted permutations as an unordered
set, replay all 1,009 emissions and all 93 ties per plant, and
pass global decoding and inversion checks. This gives a
constructive route when the correct cyclic table is available.

One anchored label left ambiguities on the first plant. The
revised search distinguishes two labels and enumerates their
possible images under an automorphism sending 0 to 1. A prime
83-cycle has a power with that image. The refined color classes
were singletons and each plant had 41 verified automorphisms
with that image. Exactly one was an 83-cycle, which determines
the cyclic subgroup and therefore the unordered shift book.
The single-anchor failure occurred before any Eyes evaluation.

All four archived Eyes tables violate necessary invariants
for a shared ring. The easiest one to see is that a translation
book either contains the identity, giving all 83 self-landings,
or omits it, giving zero. The original and refitted tables at
17 inputs have 8 and 11 self-landings. The two at 37 inputs
have 18 and 22. Degree- and loop-preserving switches of both
true controls also lose cyclic symmetry, detectable through
reciprocal-edge counts. Both refitted planted tables likewise
fail the cyclic test even though the corresponding true tables
are cyclic. Thus arbitrary-table refitting can discard the
structure needed for this recovery route.

A separate check ignored ring symmetry. Each forced same-code
component was pinned in turn. A bipartite matching then
extended its edges to a permutation, removing any edge that
would share a source, share a target, or form a forbidden
shortcut with a pinned edge. All 16,272 components across six
tables passed, including 960 and 2,599 for the refitted Eyes
tables at 17 and 37. This check permits conflicts among the
newly matched edges and permits different matchings to reuse
an edge. The two Eyes tables therefore still lack a global
non-cyclic codebook.

An independent audit reconstructed both recovered books,
checked every archived automorphism and invariant, and
recomputed the constrained matching certificates using an
independent component partition and shortcut predicate.
Small graph preflight checked discrete refinement against
exhaustive automorphism enumeration. Exact source, table,
recovered ring, book and receipt hashes are archived. Tests
use exposed inputs, including all 1,036 cells, with zero-based,
header-inclusive, half-open coordinates. There is no held-out
prediction, Eyes key or plaintext.
