# How much must the relative deck order change?

For equal-index E1/W1 readings in a fixed-head deck model,
at least nine updates must differ if any competing update
pair differs at no more than four deck positions. The
unrestricted bound is eight. No plaintext alignments are
imposed beyond the choice to compare equal raw indices.

| Aligned pair | At most 2 positions | At most 3 | At most 4 | At most 8 | Unrestricted |
| --- | ---: | ---: | ---: | ---: | ---: |
| E1/W1 | 13 | 10 | 9 | 8 | 8 |
| W1/E2 | 20 | 15 | 13 | 9 | 9 |
| E4/W4 | 28 | 19 | 14 | 11 | 10 |
| E4/E5 | 23 | 15 | 12 | 9 | 9 |

Every entry is a lower bound on the number of differing
position updates. Both raw alignments give the same displayed
values. With 2, 3 or 4 positions, the lower bound increases
in all 72 pair/framing comparisons. With 8 positions it
increases in 18. Other pairs and unmatched suffix lengths
are in the result receipt.

## A concrete nine-position obstruction

In equal-index E4/W4 raw `[65:91)`, the only cut that
allows one relative order change is between raw 76 and 77.
The two partial label maps across that cut force nine
positions to change. For instance, the early map pairs
E4 label 56 with W4 label 63. The late map pairs E4 label 3
with the same W4 label. A permutation can give only one
of them that image, so both 56 and 3 must change images.
Five other disjoint conflicts bring the count to nine.
Thus the interval needs two differing updates under an
eight-position cap, regardless of the plaintext identities.

## Method and scope

For two decks emitting from the same fixed position, each
paired output constrains their current relative label
permutation. Equal position updates preserve it. Unequal
position updates change as many images of the relative label
map as the number of slots on which the updates differ.
Different input symbols may still select equal updates.
Variable read slots can break the observation-to-permutation
link, so this result does not apply to such a readout in
general. Both panels may start with arbitrary different decks.

For a single cut, take the union of the earlier and later
partial bijections as a bipartite graph. Ignore isolated
edges, which can be shared. In each remaining path or cycle,
every participating source must change image and every
participating target must change preimage. If there are L
such sources and R such targets, the exact minimum is
`max(L,R)`. To attain it, keep all consistent edges shared.
The involved sources and targets are disjoint from those
edges. Add unused vertices on the smaller side to balance
the sets, extend both partial bijections within them, and
complete the same bijection on all remaining vertices.

Intervals charge one change when one cut suffices, and two
when no single cut suffices. Disjoint transition intervals
can be summed. Separately, each observed partner switch for
one label forces that label's image or preimage to change
between its successive observations. The final number takes
the larger of the interval packing and the switch-count
bound. The bounds do not certify that a trajectory with
exactly that many changes is possible. Equal-index results
do not apply directly across an insertion or deletion.

All 1,036 corpus symbols were already exposed, and all 36
panel pairs were analyzed at both raw starting positions.
Unmatched suffixes are explicit in each record. The code
verified all 21,736 distinct four-card partial-map pairs
and 3,500 five-card pairs by exhaustive completions. Fifty
physical 83-card controls preserve the bounds, and two
explicit physical examples distinguish a two- from a
three-position change. Relabeling preserves all target
bounds. The independent audit checked 2,521 interval
certificates across 36,916 candidate cuts and recomputed
all switch counts. Raw coordinates are zero-based and
header-inclusive. There is no statistical significance,
mechanism identification, or plaintext claim.

```text
uv run --no-project python -B experiments/relative_move_bounds/run.py
uv run --no-project python -B experiments/relative_move_bounds/audit.py
```
