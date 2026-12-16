# Eight-point pair geometry

The four N577 alignments cannot share an action on the 28 unordered
pairs of eight points if the stutter's group-level move is induced
by swapping just two points. Slot permutations within each triple
remain arbitrary. The final model fixes the swapped points to 0
and 1 by vertex renaming and applies no first-label coordinate
constraint. One 20-second single-worker CP-SAT run returned
INFEASIBLE.

A weaker model with the identical stutter cycle structure, six
two-cycles and sixteen fixed triples, but arbitrary permutations
for the three other relative maps, produces a replayed witness.
This locates the restriction in the common vertex geometry with
a one-swap stutter, beyond the quotient cycle counts alone.

The initial twelve-second model recovered the supplied-coordinate
plant, but blind recovery, one-swap target and unrestricted
vertex-action target returned UNKNOWN. The symmetry-reduced
geometric blind plant still returned UNKNOWN at twenty seconds.
The cycle-type relaxation recovered its blind and known plants.
These recovery limits qualify the search coverage; the exact
one-swap INFEASIBLE status does not exclude general vertex moves.
The solver exclusion is not backed by a separate proof checker.

Every returned witness was checked against all edges and occupancy;
geometric witnesses were replayed as unordered endpoint sets.
All 1036 cells loaded, and all four selected windows were previously
exposed. The receipts include hashes. pairs_initial.json retains the
initial run; PAIRS_INITIAL_PLAN.md reproduces its plan hash.
