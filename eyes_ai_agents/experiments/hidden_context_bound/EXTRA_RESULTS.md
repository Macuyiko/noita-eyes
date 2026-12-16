# State-space sizes 96 through 99 are excluded for a group-valued cipher

Under the full four-window equality policy and deterministic
decoding, the internal group of a regular group-valued cipher
must have at least 100 elements. The entry-trimmed policy
requires at least 96 elements. These are lower bounds on the
whole group, including unvisited states.

All sets of zero, one and two extra duplicated eyes were
enumerated. At order 98, elementary quotient tests leave
254 sets. The index-two kernel must have an abelian quotient
of order 49 if the relative subgroup has order 98. This
shrinks the list to 36 sets. A relative subgroup of order
49 is already ruled out by the balanced-path certificates.
If the subgroup has order 98, its order-49 normal subgroup
is abelian. The splitting involution can fix or invert
the whole kernel, cases excluded by the counter bounds.
The remaining mixed action fixes one coordinate and inverts
the other over the field of seven elements. All 88 residual
deletion and sign combinations in this mixed model force an
intra-component collision.

Orders 97 and 99 are abelian and violate the full-policy
bound. The entry-trimmed sweep excludes 93 and 94, with one
residual deletion at 95. Every group of order 95 is abelian,
so it violates the entry-trimmed counter bound. Order 96 is
open under entry-trimmed ties. Group order 100 is open under
full ties. Nonregular permutation actions are outside the test.

The same deletion sweep preserved the shuffled order-96
plant. The order-98 index check and mixed-coordinate check
each passed a plant, and the deliberate collision was caught.
The first index-check attempt was interrupted because the
plant's determinant-minor enumeration grew too large.
The rerun used deduplicated minors and exact rank checks on
target cases, with literal compatibility checked on the
plant. All 1036 cells loaded and all alignments pre-exposed.
Input and code hashes are stored in the three receipts.
