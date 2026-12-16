# Omission-coordinate recovery with and without supplied corrections

Both hidden-key planted instances reached active search and returned
UNKNOWN at the 20-second limit. Under the declared gate, the Eyes
formula was built and the solver was skipped. Both known generating
rings pass the pinned transformed models and exact replay.

Supplying only the true differences for the first 62 of 93 ties
changes the result. In each plant the solver returns all 31 remaining
differences correctly and recovers every active position in the
generating ring, up to the rotation anchor.

| Plant | Hidden search start | Hidden wall | Wall with 62 supplied | Reported branches with 62 supplied | Recovered active positions |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 0.58 s | 20.184 s | 0.024 s | 0 | 71 / 71 |
| 1 | 0.63 s | 20.184 s | 0.014 s | 0 | 75 / 75 |

This is an exposed diagnostic. The first 62 coordinates consist
of all H1 and H2 ties and the first H3 tie. Neither the amount nor
the arrangement of supplied information was swept. The consistency
equations alone have 9 and 13 linear degrees of freedom over GF(83)
among the remaining 31 coordinates. They force one individual
suffix coordinate in plant 0 and none in plant 1. The full model adds
the ternary domains, admissible distinct ranks and exact arc
orientation. The test does not establish uniqueness or the minimum
amount of useful supplied information.

The transformed model replaces the original rank-difference equations
with equivalent row-reduced equations. Reversing all row operations
reconstructs the complete original augmented matrix. The result
records all model, key, data, output and log hashes. The audit checks
the terminal statuses, budgets, search phase, full reversible-ring
replays and the hidden correction values. All cases use the full
1,036-cell exposed datasets and zero-based, header-inclusive,
half-open coordinates. There is no recovered Eyes key or plaintext.
