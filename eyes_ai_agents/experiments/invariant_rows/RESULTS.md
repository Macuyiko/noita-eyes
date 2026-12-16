# Shared rows with row-dependent permutations

Gap 11 and all four registered maps admit a shared 84-cell
partition into 28 rows of three. A direct audit completed all
six nonredundant partial maps as literal 84-element permutations
preserving this partition, including the dummy cell. The two
E4/E5 overlaps were both imposed. Gap 12 at width 3 is UNKNOWN.

| Row width | Joint gap 11 | Joint gap 12 | Drop either overlap, either gap |
| --- | --- | --- | --- |
| 2 | UNKNOWN | UNKNOWN | UNKNOWN |
| 3 | SAT | UNKNOWN | UNKNOWN |
| 4 | UNKNOWN | UNKNOWN | UNKNOWN |
| 6 | CP-SAT infeasible | CP-SAT infeasible | UNKNOWN |
| 7 | CP-SAT infeasible | CP-SAT infeasible | CP-SAT infeasible |
| 12, 14, 21, 28, 42 | Certificate excludes | Certificate excludes | Certificate excludes |

The gap-11 witness logically also satisfies either weaker
gap-11 overlap policy at width 3, although those independent
solver runs timed out. The two full-policy width-6 and all
width-7 exclusions are native solver results. Larger-width
exclusions were independently checked by propagating the
previous eight-label capacity certificates.

The planted positive control timed out in the solver.
Its supplied partition passed independent full completion.
The 83-cycle negative control passed. A second pair-variable
encoding initially failed to import, then was stopped after
157 CPU seconds in its first positive control with no output
or target runs. Neither timeout constitutes an exclusion.

In the prespecified retrospective diagnostic the frozen gap-11
width-3 partition produced 19 novel flank predictions with
known target rows. Only two contained the actual target.
The sole exact-symbol prediction missed. This measures the
fit's ability to continue the maps outside their original
windows. Those cells were previously exposed, and the
alignment may end at the fitted boundary. The result gives
no confirmation that the fitted rows represent a historical
mechanism or that gap 11 is preferred.

Full 1036-cell corpus loaded. All raw coordinates are zero-based
and header-inclusive. Hashes accompany results and completions.
