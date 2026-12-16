# Two proposed ties rule out short-cycle landing-skip books

A globally unambiguous book whose code permutations contain
only cycles of length at most three cannot satisfy the proposed
equalities E2[66]↔E2[101] and E4[59]↔E5[60] together.
This uses four cells, regardless of alphabet size or the other
91 proposed equalities.

| Output cell | Observed triple | Proposed input |
| --- | --- | --- |
| E2[66] | (81, 61, 34) | U |
| E2[101] | (45, 77, 25) | U |
| E4[59] | (25, 38, 45) | V |
| E5[60] | (26, 8, 34) | V |

First, U and V must differ under the landing-skip rule with
arbitrary cycle lengths. The predecessor of output 34 in
the permutation for U lies in {81,61}, while the predecessor
in the permutation for V lies in {26,8}. These sets are
disjoint.

But the two middle rows traverse the same unordered pair
{25,45}. When cycles have length at most three, every
nonreturn observation puts its two endpoints in one cycle
of the selected input. Such a pair can belong to only one
input. Two cycles containing the pair either have a direct
edge in common, giving an ordinary collision, or have
direct edges in opposite directions. In the second case a
three-cycle's reverse skip collides with the other's
direct edge. A two-cycle already contains both direct edges.
Therefore U and V would have to be equal.

The contradiction persists in the full 93-tie policy and in
the subset containing the first two windows. Each other
window subset passed the local single-code test. Removing
either of the two certificate ties clears this particular
local conflict. Such passes leave complete codebook
consistency open.

## Consequence with longer cycles allowed

The cycles used by the two middle rows must include at
least one of length four or more. If both rows are ordinary,
both cycles must be long. A two-cycle gives overlapping
direct edges. A three-cycle gives a reverse skip that
collides with the other ordinary edge. If both rows skip,
both cycles must also be long, since a three-cycle implies
an ordinary reverse edge. If exactly one row skips, the
skipping cycle must be long. The ordinary cycle can have
length three.

The audit enumerated every permutation of the nine labels
in the certificate and checked compatible code pairs in
every state on those labels. It obtained the predicted
minima of 2, 1, 1 and 2 long cycles for ordinary/ordinary,
ordinary/skip, skip/ordinary and skip/skip respectively.
Each case has a checked 83-label pair of maps that realizes
the four observations. These witnesses show the bounds are
sharp for these four cells. They do not fit the full Eyes.

## Full positive controls

Two new 83-label books with 17 and 37 inputs use parallel
classes of affine lines on 81 ternary points, with two extra
labels inserted into each input's cycles. The choices of
which line to split ensure that no unordered pair is used
by two inputs. Each input contains one two-cycle and 27
three-cycles. Both books are reversible and globally
unambiguous and replay every one of the 1,009 emissions and
all 93 proposed ties. The observed graphs need no fixed
three-part structure. These controls pass every local
policy subset and the independent state and replay audit.

The actual check used all exposed 1,036 cells and raw
zero-based, header-inclusive, half-open coordinates. Source,
control key, input and audit hashes are recorded. There is
no held-out test or recovered Eyes plaintext.
