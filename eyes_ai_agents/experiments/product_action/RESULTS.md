# Row and column permutations with unknown eye coordinates

Neither Caboose gap can share a reversible row-and-column action
with the registered maps on any nontrivial 84-cell rectangle.
This holds with an arbitrary common relabeling of the 83 eye
symbols. The exclusion also holds after dropping either one of
the two E4/E5 overlaps, with the other kept.

A direct certificate uses eight labels that must all lie in
different rows. For any pair among those eight, assume the two
are in one row. A map and its inverse must both preserve the
same-row relation, so each implication propagates through
observed edges. Merging overlapping implied groups eventually
requires at least 74 labels in a single row for every pair,
for either gap. No rectangle has both eight or more rows on
its shorter side and a long side of that capacity. After
dropping either overlap, independently verified eight-label
certificates still force at least 73 labels for every pair.
The first Caboose map duplicates constraints from the first
registered map and was also removed in these sensitivity runs.

Registered maps alone exclude 2x42, 3x28, and 4x21, with
independent row-capacity certificates. The 6x14 and 7x12
registered-only cases timed out and remain unresolved. The
joint gap-12 7x12 solver also timed out. Its exclusion comes
from the separate certificate. The planted sparse 7x12
action recovered a compatible relabeling and the 2x2 negative
control was rejected.

The result concerns direct separable permutations on an 84-cell
alphabet under these joint map hypotheses. It also covers
separable products with more factors, which can be grouped into
two coordinates. A reversible rule whose column move depends on
the row is outside this test. The observed isomorphs and their
interpretation as a joint reversible action are separate.
All 1036 cells loaded and previously exposed, zero-based
header-inclusive coordinates. Input and code hashes are stored
in result.json and certificate.json.
