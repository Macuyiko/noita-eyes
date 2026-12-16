# N2258. How much exact copying can the single spare tolerate?

All nine exposed panels, raw zero-based header-inclusive coordinates.
Common deck reset at raw 1. The five previously selected comparisons
from branch_phase have 154 aligned pairs, counting overlapping passages
as aligned comparisons, not independent samples. This is a retrospective
necessary condition, no statistical ranking or prediction. No alphabet
cap or particular shifts. Allow any fixed input-dependent rotation.
The swap with the spare is performed on each read as in N2246.

## Interior obstruction

Call the fixed translation during identical inputs in E4[79,88) vs
W4[82,91) A and the one in W1[47,57) vs W1[77,87) B. Name each
physical slot by its occupant just after raw 1. We observe

| alignment | raw positions | ordered slots |
|---|---|---|
| A | E4 79, W4 82 | 67 to 78 |
| A | E4 87, W4 90 | 44 to 79 |
| B | W1 47, W1 77 | 44 to 46 |
| B | W1 56, W1 86 | 79 to 78 |

Applying A then B to slot 44 reaches 78. Rotations commute, so B then A
must also reach 78. That requires A to send 46 and 67 to 78, impossible.
The swaps do not commute in general. The relative rotations on the
physical positions during each copied run do. This contradiction survives
removing nine comparisons from both ends of each original alignment.
No claim that either run actually is repeated plaintext.

## Bound

Cut each alignment at proposed unequal inputs. Each remaining run must
use a single displacement. For each run alone and every two runs together,
test the slot difference equations on each connected component, allowing
independent displacements, no packing across components and no constraints
between separate pair tests. Every impossible interval or pair of intervals
requires at least one unequal comparison in its union. Shorten conflicts
while they remain impossible and add the resulting clauses to a minimum
hitting-set problem. Continue until an optimal hitting set leaves only
passing runs and pairs. Six CP-SAT workers, at most 500 iterations per
case, all four finished. Bounds are exact for the relaxed interval test
and only lower bounds on mismatches in a physical key.

| comparisons | keep 60 weak ties where included | no ties |
|---|---:|---:|
| All 154 | 11 | 10 |
| Omit first column of each, leaving 149 | 7 | 7 |

Trimmed tests drop the entry comparisons including any ties there.
The 11 and 7 bounds concern different scopes and cannot be added.
W1S alone fails after removing just its first column. It includes a
two-cycle 54 to 6 to 54 and a path 23 to 43 to 82. A rotation with
a two-cycle cannot also have three distinct successive positions.

Run hold2_align.py with ortools, then hold2_align_audit.py. Ten planted
two-window tests from hold_class exercise arbitrary rotation tables.
The audit locates slots via explicit physical swaps, tests every shift
pair independently for each impossible clause, recomputes hitting-set
minima by recursion and checks surviving run pairs and symmetric trims.
The JSON files contain the cuts, relative offsets, input and code hashes.
