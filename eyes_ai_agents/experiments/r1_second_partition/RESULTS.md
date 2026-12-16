# Partitioned separator search

The raw-0 reset case with `(+2,-2)` rotations is excluded.
The consecutive-alias short-rotation grid now stands at
**30 excluded, two unresolved**. Both unresolved histories
use the `(-2,+2)` even/odd rule and have a possible first
separator at raw position 1 in every panel.

| Partition | Exhausted | Capped | Final full fits |
| --- | ---: | ---: | ---: |
| Second separator in selected panel | 19 | 2 | 0 |
| Third separator in E3 for the two caps | 12 | 2 | 0 |

The raw-0 `(+2,-2)` history was split on E1's second
separator. All three admissible positions exhausted.
For the two other histories, the split was on E3.
Only raw position 3 remained possible as its second
separator and raw position 5 as its third. The raw-1
branch with E3's second separator at raw 2 produced
a partial witness and then exhausted over the full
panels. The final two candidates reached the time
limit at eight separators.

For either unresolved case, E3 and W2, W3, E4, W4
and E5 all have the same ciphertext at raw positions
`[1:6)`. After the first separator at raw 1, they have
the same deck, previous label and word phase. Therefore
within this model all six would have to place separators
at raw 1, 3 and 5. This follows conditionally from the
branch exclusions and deterministic decoder; both final
branches still need a compatible schedule.

The selected panel minimizes the number of locally
admissible second endpoints. A terminal tail is included
when the local test admits one. Each second endpoint
gets its own search; the two caps get a further disjoint
partition over locally admissible third endpoints.
The 83-card solver retains both N1223 phase and fallback
conditions. Each stage is bounded by 60 million nodes
or 105 seconds. The search uses all panel rows with
the stated reset offset, no language or plaintext
alignment assumptions, and an already-exposed corpus.
Saved indices are local to their reset; this report
uses zero-based, header-inclusive raw positions.

Partition coverage was checked against 246 feasible
tiny-deck traces. Split and unsplit classifications
agreed on two full-size physical controls and two
previous negative cases. Both full generating separator
schedules were recovered under forced second and third
endpoints. The audits recompute both endpoint lists,
verify serialized input hashes and replay the one
target prefix witness.

```text
uv run --no-project --with numba==0.68.1 python -B experiments/r1_second_partition/partition.py
uv run --no-project python -B experiments/r1_second_partition/audit_partition.py
uv run --no-project --with numba==0.68.1 python -B experiments/r1_second_partition/third.py
uv run --no-project python -B experiments/r1_second_partition/audit_third.py
```
