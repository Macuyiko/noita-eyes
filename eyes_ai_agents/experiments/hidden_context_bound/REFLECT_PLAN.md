# A counter with a direction bit

Model the full state as a group element. Plaintext multiplies the
state on the right by a fixed move. The group is a generalized
dihedral group A semidirect C2, where A is abelian and reversing
direction negates all coordinates. An aligned pair of traces has
a constant left relative move. Enumerate the 16 choices of which
of the four window moves reverse direction.

Discard eyes forced to have multiple states under each N583
policy. Along a path through the remaining eye labels, accumulate
the relative product symbolically, including inverse edges. A
path between different labels with formal identity product
requires an extra duplicated eye. A closed path whose product
reverses direction also requires an extra duplicated eye.
Disjoint certificates count separately. Search to eight edges,
at most 250000 partial paths per sign assignment and policy.
Use the existing bounded packing and hitting search independently
for each sign choice. The smallest bound over sign choices applies
without knowledge of the moves. These are necessary conditions.

Check paths against raw coordinates and independently evaluate
selected certificates in several finite dihedral groups.
Synthetic controls use the same sparse window sizes with a
shuffled 96-state readout and thirteen duplicated labels, and
require that the planted parity gives no false contradiction.
All observed windows pre-exposed. No solver or plaintext fit.
