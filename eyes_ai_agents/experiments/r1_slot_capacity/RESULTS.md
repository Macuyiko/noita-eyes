# Ordinary slot inventory and separator reuse

The two remaining first histories for raw-1 reset with
`(+2,-2)` rotations are excluded. The cumulative grid is
now **29 excluded, three unresolved, zero full fits**.

| Test | Histories exhausted | Histories capped |
| --- | ---: | ---: |
| Ordinary slot inventory and root domain tightening | 1 | 4 |
| Start-of-word fallback tightening on the remainder | 1 | 3 |

The first exclusion had a simultaneous first separator at
raw position 1 and exhausted after 7,509,055 nodes. The
second had a simultaneous first separator at raw position 2
and exhausted after 9,853,796 nodes. The three remaining
histories hit 12 million nodes at eight boundaries.

The existing model has 29 ordinary 2-card pools and seven
ordinary 3-card pools. Its physical deck therefore has
29, 29, 7, 7 and 7 slots of the five ordinary phase types.
The added Hall test rejects any set of constrained slots
that has fewer available type assignments than slots. The
search uses admitted types to remove conflicting candidate
root positions and repeats when another card becomes fixed.
The second pass also uses ordinary phase observations from
the first cell of a word whenever the previous separator
card is still in a separator slot. A previous separator in
that position cannot trigger an ordinary fallback chain.
The constraints remain necessary even without enforcing the
exact grouping of slots into pools.

Both passes recovered both planted full separator schedules.
The inventory test matched direct assignment on 640 small
fixtures. The fallback rule independently agreed with the
physical encoder at 2,583 ordinary cells across all 16
rotation pairs. The receipt audit checks source and input
hashes, target coverage and both generating control decks.

All 1,036 original corpus symbols were already exposed.
Raw-1 reset skips the first cell of each panel. Saved
positions are local to the framing. Add the reset offset
for header-inclusive zero-based coordinates. No language
or plaintext alignments enter the search.

```text
uv run --no-project --with numba==0.68.1 python -B experiments/r1_slot_capacity/run_capacity.py
uv run --no-project --with numba==0.68.1 python -B experiments/r1_slot_capacity/tight_start.py
uv run --no-project python -B experiments/r1_slot_capacity/audit_capacity.py
```
