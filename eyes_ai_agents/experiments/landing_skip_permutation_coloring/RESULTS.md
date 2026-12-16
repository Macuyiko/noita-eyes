# From first-landing tables to full code permutations

The two original Eyes tables at 17 and 37 inputs are impossible.
Both classify W1[25] = (49,1,29) and E2[25] = (49,1,69)
as skips. That would require the unique code containing 49→1
to send 1 to both 29 and 69. Therefore any valid table must
include at least one of 49→29 and 49→69. This particular
constraint follows from ciphertext alone.

The same-code conflicts below count pairs of edges inside a
forced equality component. They are diagnostics and can share
the same underlying cause. The Hall checks at each label ask
whether incoming and outgoing edges can be paired with all
shortcuts forbidden and all observed same-code pairings preserved.

| Table | Input count | Same-code conflicts | Failed local matching checks |
| --- | ---: | ---: | ---: |
| Plant 0 true | 42 | 0 | 0 |
| Plant 0 projected | 42 | 197 | 2 |
| Plant 1 true | 42 | 0 | 0 |
| Plant 1 projected | 42 | 318 | 4 |
| Eyes original | 17 | 263 | 1 |
| Eyes original | 37 | 158 | 3 |

Each collision path yields a necessary Boolean clause for the
unknown support. After adding those clauses, both controls and
both Eyes degrees yielded new tables that pass forced equality
closure and every local matching check.

| Data | Tables examined | Verified clauses learned |
| --- | ---: | ---: |
| Plant 0 | 13 | 532 |
| Plant 1 | 31 | 1,889 |
| Eyes at 17 | 11 | 438 |
| Eyes at 37 | 10 | 345 |

Different labels can still choose locally valid pairings that
cannot share a common set of global code permutations. To test
the full problem, the exact fixed-table CNF used one color for
each forced component, with disequality at repeated sources,
repeated targets and forbidden shortcuts. Both 42-input planted
tables were searched without known colors. Sixteen Painless
workers launched at 29.57 and 28.20 native seconds. Every
worker recorded conflicts and decisions before the 60-second
limits. Both verdicts were UNKNOWN, so the registered full
coloring gate kept the refitted Eyes tables out of native search.

The independent audit checked each archived collision path,
Hall obstruction, all 3,204 learned clauses, the new tables'
local matching feasibility and every CNF clause against the
known planted assignments. It also checked the terminal
Painless counters. The two exact CNFs have 9,234,270 and
9,244,842 clauses. Inputs, planted keys, formula and log hashes
are pinned in the receipts.

All table tests use 1,009 emissions from the exposed 1,036-cell
corpus or corresponding planted sources, and include all 93
proposed equal-input ties. Coordinates are zero-based,
header-inclusive and half-open. This excludes the two original
tables for the Eyes while leaving both alphabet sizes open.
No full Eyes key or plaintext was obtained.
