# The 80-point affine orbit without a fixed-origin assumption

Assume the first eight selected passage maps extend to affine
permutations of one injective chart in F5 cubed. They connect
80 observed labels with either first-cell policy. For this
test suppose those labels are exactly one orbit O of size 80.
Its complement B consists of 45 grid points and is invariant.
The sole target is the full 1,036-symbol corpus. Positions are
zero-based, header-inclusive and half-open. All spans are exposed.

## Plane counts and parallel classes

Use the N1089 incidence equations for planes, with 45 points
in B and a transitive orbit of size 80. There are exactly 17
possible inventories. Eight contain at least one plane fully
in B. Of the other nine, seven fail because the 155 plane
counts cannot be packed into 31 parallel classes, with five
planes and a total of 45 missing-point incidences per class.
The two remaining inventories are as follows.

| Missing points per plane and counts | Parallel-class packings |
|---|---:|
| 5 (24), 9 (95), 10 (16), 13 (20) | 11 |
| 5 (24), 9 (75), 10 (48), 15 (8) | 5 |

In the first inventory a plane meeting B in 10 points must
belong to a parallel class of type (5,10,10,10,10). This follows
by listing all five-term combinations of the available sizes
that sum to 45. The 16 planes of type 10 give four such classes.
Select the unique plane meeting B in 5 points from each of
these classes. The four selected planes are invariant as a
family, and each contains 20 points in O. Transitivity makes
the number of selected planes through a point of O constant.
There are exactly 80 incidences, so each orbit point belongs
to one selected plane. This gives four classes of size 20.

In the second inventory, select the eight planes meeting B
in 15 points. Each contains ten points of O and the same
argument forces exactly one selected plane through each
orbit point. This gives eight classes of size ten.

## Checking the possible partitions

The affine permutations must transport equality of membership
in a class of either partition. In the four-class case, eight
maps force 0, 3, 5, 8 and 11 to belong to different classes
under either first-cell policy. Equating any pair would force
more than 20 labels into a single class. In the eight-class
case, six maps force nine distinct classes under either
policy by the same argument at capacity ten.

If exactly one plane lies fully in B, it is invariant and
the other four parallel planes contain all of O. The same
transport check forces five classes at capacity 25 under
both policies, using just H1, H3, H5 and the stutter.

If exactly two planes lie fully in B, they intersect in a line
and their union accounts for all 45 missing points. Their
parallel-class coordinates can be exchanged. This is precisely
the geometry whose 256 possible exchange patterns per policy
were ruled out in N1088, regardless of how that geometry arose.

## Scope and verification

The budget was exhaustive plane inventories, exact parallel
packing for the nine inventories without a fully missing
plane, and the two exposed passage policies. The check
recounts inventories and packings by independent algorithms,
verifies 112 pair certificates and replays all 512 earlier
two-plane certificates. A physical positive control, the
complement of two intersecting planes, retains its true
inventory and parallel-class packing.

Together with N1088 through N1090, this leaves only main
orbit sizes 124 and 125 under either eight-map policy. Thus
the eight passage lifts require at least 41 unseen symbols,
without the W1/E2 bridge or any assumption about translations
or common fixed points. The result is conditional on joint
affine passage lifts. It supplies neither a chart nor a
plaintext prediction. The result pins the full corpus, code
and reused certificates by SHA-256.
