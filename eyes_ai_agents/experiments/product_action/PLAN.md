# Reversible row and column actions under a common relabeling

Embed the 83 observed labels in one 84-cell rectangle. Each
partial map must extend to a row permutation and a column
permutation applied independently. Test all rectangles up to
transpose, 2x42, 3x28, 4x21, 6x14, 7x12. Require all registered
maps and each Caboose variant in separate joint cases. If a
combined case is excluded, test registered alone to locate the
restriction. This is a direct action on eye labels, without a
plaintext or deck-state identification.

A SAT witness must replay every supplied edge with an injective
relabeling. Exact UNSAT excludes only the specified combination.
One CP-SAT run per cell, 12 seconds per run, single worker. If
joint fitting succeeds, compare the two gaps as compatibility
only. Full corpus previously exposed, no holdout. Recover a
fresh planted grid under randomized eye labels, with 7 sparse
maps of the target sizes, and reject a 3-cycle on a 2x2 grid.
Check forced pair implications and witness replay separately.
