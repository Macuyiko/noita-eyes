# Compare observed isomorphs with the existing matched input controls

Independently regenerate the same 32,768 full N949 trials, with
their frozen seeds, rings, books, zero masks and assumed input
ties. Use exactly the three N950 contiguous windows, including
the two state cells at the start of each. Do not discover or
choose other windows on the synthetic traces or target.

For each window, compare the complete label repetition patterns
of the two copies. Require exactly equal patterns. Also record
whether the matched pattern has at least the number of repeated
positions in the corresponding Eyes window, measured as length
minus distinct labels. A perfect match with all labels distinct
therefore does not count when the Eyes has repeats. Record the
repeat counts by relative parity and the number of cross-parity
matched repeat pairs. Compute single-window and joint counts,
and the counts jointly having seven or more tied skips. Record
whether the true generating ring translates each whole window
or only preserves separate even and odd displacements.

This is a retrospective comparison with already exposed,
historically selected windows. It quantifies behavior under the
four specified generators and fixed placement, without a null
for finding or selecting isomorph windows in general. No
historical cipher p-value or family exclusion. Keep the full
trial metrics, match the frozen skip records, and audit pattern
and rank-shift calculations independently. Use the full
1,036-cell corpus shape and exact source/key/code hashes.
Coordinates zero-based, header-inclusive and half-open.
