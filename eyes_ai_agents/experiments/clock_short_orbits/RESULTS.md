# Several short clock cycles still need a large alphabet

For an arbitrary fixed update whose cycles all have at
most 22 positions, a shared reset deck needs **at least
55 read heads** with the first cell included and **at
least 54** with it omitted. These bounds are independent
of any plaintext alignment. The search covers every
cycle partition of 83 within the stated size limit.

| Maximum cycle length | Bound type | Raw 0 | Raw 1 |
| ---: | --- | ---: | ---: |
| 10 | Distinct label allocation | 59 | 59 |
| 16 | Distinct label allocation | 55 | 55 |
| 22 | Sum of independent cycle minima | 52 | 51 |
| 22 | Distinct label allocation | 54 | 53 |
| 22 | Physical joint matching | **55** | **54** |

At maximum length 22, 217 raw-0 inventories and 33
raw-1 inventories survived the first distinct-label
allocation at its minimum head count. The final search
tested all 250 inventories against their actual allowed
head sets and found no compatible deck. There were no
capped types or inventories in the final search. Higher
head counts and any cycle longer than 22 remain open.

## What makes an orbit work

If label c sits at rank r of an l-cycle, every occurrence
at time t must be read from head `(r-t) mod l`. For each
length through 22 we enumerated head sets up to cyclic
rotation and matched all ranks in that cycle to different
eligible labels. This gives a sharp minimum for any one
orbit. Adding those minima over all integer partitions
is a relaxation that can reuse labels in multiple orbits.

The distinct-label check counts which labels can belong
to any locally valid orbit. It then assigns all 83
labels once to types with specified lengths and head
counts. It can still group labels that work in different
head sets or at incompatible ranks. For example, in the
raw-1 case the 13-position 8-head and 15-position 9-head
types each admit exactly one canonical head pattern.
Put both together, and rank 8 in the first orbit and rank
13 in the second can each hold only label 27. That pair
of choices cannot occur in a single deck.

The final completion enumerates all canonical head
patterns of each type used by a surviving inventory.
It then checks one global rank-to-label matching. If a
physical orbit width could have been represented in the
relaxation at a strictly cheaper cost, the resulting
relaxed deck would have fallen below the already
certified minimum. Thus the final inventory lists cover
every physical deck at the two tested minima.

## Verification

The full 1,036-cell corpus was previously exposed. The two
framings include or omit the first symbol of each panel.
Time in the saved patterns is relative to the reset.
All 44 local minima completed. Both local enumeration
forms passed 100 tiny rank-enumeration tests. Two
shuffled mixed-cycle plants preserved their true orbit
memberships. The cached join recovered a compatible
full plant deck and the audit independently replayed all
its ciphertext. The allocation audit enumerated 36,718
raw-0 and 29,013 raw-1 length-and-cost inventories to
verify the 217 and 33 minimum survivors. The final audit
checks every join input hash, catalogue coverage and
status. No plaintext, historical key, or mechanism
identification is claimed.

```text
uv run --no-project python -B experiments/clock_short_orbits/run.py
uv run --no-project --with ortools==9.15.6755 python -B experiments/clock_short_orbits/disjoint.py
uv run --no-project python -B experiments/clock_short_orbits/join.py
uv run --no-project --with ortools==9.15.6755 python -B experiments/clock_short_orbits/audit.py
uv run --no-project python -B experiments/clock_short_orbits/join_many.py
uv run --no-project python -B experiments/clock_short_orbits/audit_join.py
```
