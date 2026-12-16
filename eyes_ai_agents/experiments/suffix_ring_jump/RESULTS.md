# A shared ring satisfies H2 alone in the bounded search

One circular order of the 83 labels satisfies all 32 assumed equal
inputs in the trimmed E4/E5 alignment H2. Independently decoding the
rest of the corpus with that ring uses all 82 possible jumps. It
satisfies only 1 of 31 H1 equalities and 1 of 33 H3 equalities. Those
other positions were already exposed and the scores provide a limited
retrospective comparison.

The reversible machine keeps the two previous outputs. It removes the
newer one from a common ring and advances the selected number of steps
from the older one. It can invert that step with the same jump, and
every possible jump emits a symbol different from the newest output.
The corpus is loaded in full. Raw0 is external and raw[1:3) initializes
each panel. This leaves 1,009 emitted cells for the codec. The tested
three equality groups use N365's trimmed, entry-framed hypotheses.

| Case | Native result | Search start | Wall time | Reported branches | Reported conflicts |
|---|---|---:|---:|---:|---:|
| Known ring 0 | UNKNOWN | 0.90 s | 30.270 s | 461,627 | 24,921 |
| Known ring 1 | UNKNOWN | 0.92 s | 30.229 s | 561,020 | 24,710 |
| H1 | UNKNOWN | 0.52 s | 30.243 s | 23,700 | 0 |
| H2 | Witness | 0.66 s | 0.980 s | 78,993 | 1,954 |
| H3 | UNKNOWN | 0.51 s | 30.344 s | 397,330 | 55,988 |
| Joint H1/H2/H3 | UNKNOWN | 0.82 s | 30.250 s | 34,360 | 1 |

All runs reached search with 16 workers. Both planted rings and all
their required input ties replay independently, so the failed
calibration is in unknown-ring search. The H2 witness verifies
conditional compatibility, while every UNKNOWN remains unresolved.
No language, alphabet cap, or ring hint was supplied. The codec and
inverse were checked in 1,270,080 seven-card cases. A separate
circular-walk checker verifies each recovered jump and its inverse,
both planted controls, the target replay and solver logs. Hashes,
raw zero-based header-inclusive positions, and complete logs are
recorded with the run. No plaintext or historical key was recovered.
