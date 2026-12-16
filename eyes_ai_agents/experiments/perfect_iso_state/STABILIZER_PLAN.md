# Small stabilizer refinement

For each winning certificate, restrict to the output orbit
containing its fixed eye. If the stabilizer has order three,
a nonidentity element in it has exactly |N(H)|/3 fixed
eyes, where H is the order-three stabilizer. This count
divides the orbit size and is congruent to it modulo three.
Apply the observed fixed/moved witnesses and enumerate the
integer sizes below the first unexcluded bound.

For orbit size 75 with a three-element stabilizer, the
state group has order 225. Use the elementary Sylow
argument in RESULTS.md to show its fixed-eye count is
either 3 or 75. Independently check the elementary
finite-field calculation for the order-three action on
the order-25 normal subgroup. This is a lower-bound
refinement only, with no feasibility claim at the bound.
