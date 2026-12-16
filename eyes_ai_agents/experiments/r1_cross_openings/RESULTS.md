# Cross-panel opening constraints close the short-rotation grid

The final two cases of the N1219 short-rotation grid exhausted.
The cumulative result is **32 of 32 cases excluded**. It covers
a common arbitrary 83-card reset deck, four consecutive separator
aliases in phase order, the N1211 ordinary pool sizes and
avoid-previous rule, and even/odd steps from `{-2,-1,1,2}` in
both reset framings. The starting deck need not be structured or
seeded. Only the stated rotation grid and layout are covered.

For the final `(-2,+2)` rule, prior work forced the first
separator at raw position 1 in all panels and the second and
third separators at raw 3 and 5 in six of them. E1, W1 and E2
instead share a ciphertext prefix that diverges at raw 3.
Testing both openings against one physical starting deck leaves
the following admissible E1 second endpoints.

| Reset | E1 second separator candidates in raw coordinates | Exhausted | Capped |
| --- | --- | ---: | ---: |
| Raw 0 | 4, 6, 8, 10, 14, 16, 18, 20 | 8 | 0 |
| Raw 1 | 6, 10, 12 | 3 | 0 |

Every branch exhausted at the eight-boundary relaxation, with
6,250 to 16,804,472 nodes per branch. The stronger full model
would have to satisfy the same relaxed checks. There is no
complete or eight-boundary target witness for these branches.

The candidate list was recomputed using literal set constraints
and independent bipartite matching, in addition to the Python
projection used to generate the input. Both full-size shuffled
controls recovered their generating separator schedules with
conditions imposed on separate panels. The audit checks the
source, prior and exact serialized target input hashes. The
native engine has no retained schedule or plaintext for the
Eyes from these branches.

All 1,036 corpus cells had been inspected previously. The test
uses the complete input rows for each reset, with raw-1 reset
starting at the second cell. Saved positions are reset-local.
The table uses zero-based header-inclusive coordinates. The
result uses no plaintext alignment or language hypothesis.

```text
uv run --no-project --with numba==0.68.1 python -B experiments/r1_cross_openings/cross.py
uv run --no-project python -B experiments/r1_cross_openings/audit_cross.py
```
