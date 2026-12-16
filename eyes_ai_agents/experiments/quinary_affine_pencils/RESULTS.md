# The 100-point affine case with all first cells trimmed

Assume the first eight selected passage maps extend to affine
permutations on one injective chart in F5 cubed. The sole target
is the full 1,036-symbol corpus. Positions are zero-based,
header-inclusive and half-open. Both first-cell policies were
tested on previously exposed spans.

## The missing points force an invariant direction

For a 100-point orbit, the 25 missing points B have one of the
three N1089 plane inventories. The planar case was already
excluded under both policies. In either nonplanar inventory,
each direction of parallel planes has one of two possible
intersection patterns, obtained by distributing 25 points
over its five planes.

| Inventory | Uniform direction | Nonuniform direction |
|---|---|---|
| Sizes 1, 5, 6 | 5, 5, 5, 5, 5 | 1, 6, 6, 6, 6 |
| Sizes 4, 5, 9 | 5, 5, 5, 5, 5 | 9, 4, 4, 4, 4 |

There are 25 exceptional planes of size 1 or size 9, respectively,
and each belongs to a different nonuniform direction. There are
31 directions of parallel planes, leaving exactly six uniform ones.

Now fix an affine line L. Exactly six planes contain L. Every
point outside L lies in one of them, while every point on L is
counted six times. The sum of their intersections with B is
therefore 25 + 5 times the number of B points on L. Each uniform
direction contributes 0 modulo 5. Each nonuniform direction
contributes +1 modulo 5 in the first inventory or -1 modulo 5
in the second. Thus the number of nonuniform directions among
the six through L is 0 or 5.

Take any two uniform directions. A plane of each direction
intersects the other in a line, so at least two of the six
directions through that line are uniform. All six must be
uniform, which accounts for the entire uniform set. Their shared
line direction v is unique and invariant under all maps preserving B.
On every line parallel to v, the six planes through it have total
intersection count 30, so the line contains exactly one point
of B. Each line therefore contains four points of the orbit.

## The stutter cannot act on those lines

The 25 parallel lines form a two-dimensional affine quotient.
If the stutter acts as the identity on this quotient, each
of the moving pairs 26 to 20 and 65 to 54 must share a line.
Either equality forces at least five distinct labels onto a
four-label line, by transporting pairs through just H1, H3,
H5 and the stutter and taking equivalence closure.

If the quotient action is nonidentity, its fixed set is an
affine line or a point. It has at most five fixed quotient
points, since the stutter has observed fixed labels. But six
of them, 13, 14, 19, 21, 44 and 47, must occupy six different
quotient points. The first eight maps certify all 15 inequalities
using the same overflow test. Both arguments work with every
first cell removed and do not use the ninth W1/E2 bridge.
The exclusion does not require a particular order for the stutter.

## Remaining size 80 and check coverage

The first eight maps already connect 80 labels. After N1088,
N1089 and this test, the remaining main-orbit sizes are 80,
124 and 125 in either policy. The full ninth map rules out 80
by taking the connected observed component to 82.

There is a further restriction on size 80 even without the ninth
map. If the generated group contains a nonidentity translation,
the subspace of its translation vectors has dimension exactly
one, since 25 does not divide 80. The group acts on the quotient
by that subspace, where the main orbit has size 16. Its centroid
is fixed. The 16 vectors split into four rays of four nonzero
vectors each, since the action is linear about the centroid
and each occupied ray has the same occupancy dividing four.
The other two rays give an invariant pair of planes upstairs.
The orbit is exactly the complement of those two planes, the
geometry already contradicted by the N1088 eight-map
certificates. Thus a surviving size-80 case needs a
translation-free group with no common fixed point.

The exact budget was the two fixed passage policies and
all 45 fixed-label pairs in each eight-map case. The check
reconstructs 38 overflow certificates with the independent
N1089 graph verifier. It also checks all 775 line pencils
directly on the grid and two physical graph complements from
N1089. The pinned result includes the source, verifier and
corpus hashes. There is no unseen split and no fitted chart.
