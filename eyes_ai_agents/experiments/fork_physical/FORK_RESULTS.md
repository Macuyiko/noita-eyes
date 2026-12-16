# Exact private-history counts for the free common fork

N1182's 82,084 candidate private W4/E5 history pairs now have a physical
classification. At raw 21 the panels share an arbitrary deck. Each fork
slot can hold only one label. Within a left-map orbit, choosing a slot
for one member fixes slots for every other member. The solver propagates
the allowed orbit placements through the actual 33 shared left reads,
branches on trigger flags, and packs the components disjointly before
accepting. Unused deck positions can then be filled arbitrarily. An exact
literal replay checks every accepted example. The prefix-eight stage is
only a filter; it does not perform final packing.

| Requirement on Eyes private-history pairs | Physically compatible | Excluded from the 82,084 | Unresolved |
|---|---:|---:|---:|
| The complete 33-cell left alignment | 63,668 | 18,416 | 0 |
| Left, inserted W4[67], and E5[66:99) covariate | 42,160 | 39,924 | 0 |

For the second line, the initial 4,096-node pass found 40,165 compatible
and left 6,147 undecided; the frozen deeper pass found another 1,995 and
rejected the other 4,152. Counts refer to binary history **pairs**, never
unique decks or plaintexts. On a global rename the final counts agreed.
Both synthetic bridges' generating private histories remained compatible;
their known keys and tails were replayed before searching, but the search
was not supplied their decks. Neither matched physical compatibility nor
recovering a different useful deck demonstrates planted-key identity.

The first masked output W4[68] has exactly **81 possibilities** in this
model. Rotation and the Mongean update are derangements, ruling out old
partner 57 for the supplied E5[66]=34. The immediate no-double rule rules
out W4[67]=21. All 81 other values were constructed by the solver, even
while requiring a *single fork deck*, exact private histories, the full
shared left alignment and all of the supplied E5 right stream. Distinct
witnesses need not satisfy any of the other masked right W4 cells. Unlike
N1181 the deck entries are coupled at raw 21, but no earlier body read is
required in this pass. E4 is not constrained here. The overlapping triangle
and leaked right observations are not used. This result is retrospective.

Input from the nine full panels in `data/corpus.json`, zero-based raw,
header-inclusive, `[start:end)`. See `result.json`, `PLAN.md`, `run.py` and
the per-phase compressed status arrays. Array order = sorted input IDs,
then Python Random(118895).shuffle. Values 0/1/2/3 denote no/yes/node
cap/unstarted. The more restrictive raw-1 opening test is separate.
