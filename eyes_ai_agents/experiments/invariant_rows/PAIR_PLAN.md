# Pair-equivalence formulation

The first encoding can time out on recovery. Use a second
exact encoding with one Boolean per possible same-row pair.
Require precisely b-1 same-row neighbors, transitivity and
same-row preservation in both directions for each map.
A pair whose implication closure exceeds b is fixed false.
Try the same two controls before actual cases. Use one
Glucose4 call with a fixed 30,000-conflict cap per width
2,3,4,6,7 for each joint and sensitivity case. The existing
certificate covers wider rows. Recover and replay SAT
witnesses by constructing each full bijection. Solver
UNKNOWN remains open. This alternative was added after
the first control timed out.
