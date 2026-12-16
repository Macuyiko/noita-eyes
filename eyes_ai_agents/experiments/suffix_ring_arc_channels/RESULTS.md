# Arc constraints and conditional rank recovery

The strengthened exact model reached active search on both planted
instances. Both timed out with their keys hidden.

| Control | Search began | Wall seconds | Branches | Conflicts |
| --- | ---: | ---: | ---: | ---: |
| Plant 0 | 1.10 s | 25.276 | 630,751 | 7,291 |
| Plant 1 | 1.20 s | 25.307 | 629,123 | 7,206 |

Both known keys satisfy the strengthened model. The two controls
used 16 CP-SAT workers. The predeclared gate kept the target model
out of the timed search. The target model contains 20,120 local
order clauses, 25 modular omission dependencies (10 with exact
integer wrap cancellation), and eight sparse rank collision
constraints. The audit reproduced the model hashes and checked the
phase logs. This does not exclude any ring or establish a timing
comparison against other encodings.

## How much the omission decisions determine

An independent modular elimination on the active labels, given the
signed difference in omissions for each tie, gives the following.

| Dataset | Active labels | Rank | Groups with fixed internal spacing | Physical active placements with the true differences |
| --- | ---: | ---: | --- | ---: |
| Plant 0 | 71 | 69 | 69 and 2 | 1 |
| Plant 1 | 75 | 72 | 71, 2 and 2 | 1 |
| Eyes | 70 | 68 | 68 and 2 | Unknown |

For the controls, all 83 and 6,889 assignments after rotation were
enumerated. Two and three respectively had distinct ranks. Each
retained one physical active placement when the omission differences
were checked against the placements themselves. In each case that
placement agrees with the generating ring.

For the Eyes, if the 93 differences were known and consistent, the
relative ranks of 68 labels would be fixed. After anchoring that group
by rotation, the two remaining active labels have fixed mutual spacing
and can only shift together. The first of the pair can occupy at most
15 unoccupied slots. That gives at most 15 active placements for a
given difference vector, before checking the omission decisions.
The 13 inactive labels can be permuted through the remaining positions
in 6,227,020,800 ways per valid active placement while still satisfying
the retained ties. These are key completions, with no claim about the
number of distinct plaintexts.

The reduction uses all full exposed 1,036-cell datasets, with
zero-based, header-inclusive, half-open coordinates. Exact model,
source, log and key hashes appear in result.json and quotient.json.
There is no recovered Eyes key or plaintext.
