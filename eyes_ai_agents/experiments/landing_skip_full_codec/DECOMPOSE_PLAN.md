# Recover full control rings from their supplied tied modes

Use the same two exposed N942 controls, anchors and true tied
modes as the earlier oracle diagnostic. Eliminate the tied rank
equations and midpoint equations modulo 83. Enumerate every
active rank placement (at most 83 squared), filtering collisions.
Use all cells with three active labels to infer a codebook via
2-SAT. The codebook includes zero and forbids successive doubling
codes. Use the supplied tied modes as mandatory options.

For each compatible partial placement, consider up to 64 SAT
books and assign inactive labels to unused slots by finite
backtracking, choosing the label with fewest supported slots.
Check any full ring and book by literal replay of the entire
trace and all ties. Stop at first verified witness or 60 seconds
per control. If no result and a guard trips, report unresolved.
Neither generating ranks nor codebook are used as search hints.

This is a separate oracle capability diagnostic, with no change
to the earlier timeouts or unhinted gate. The same tied modes
are available on both cases. No unknown target modes, plaintext
or language. Hash exact inputs, key, modes and outputs.
