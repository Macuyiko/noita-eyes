# One shared buffer and a previous-eye switch

Freeze full139 and the 32 N389 cases. Each step emits its selected
read slot and swaps it with the same hidden slot. Use arbitrary
starting decks and at most 82 physical read slots. For a repeated
card previously emitted at raw t, its next emission must use the
slot read at raw t+1. For a first occurrence it is a new slot, except
for the unknown initial buffer card. Thus local read-slot paths
are determined except for one possible link out of the first read.
For each panel enumerate all initial buffer labels, exclude the
first emitted card and derive exact path equalities/differences.
Falsifier is a within-panel clash with full139 fixed heads or
the known A/B gate assignments. Follow with a cross-panel forced
slot equality test if local cases survive. Cap 32*9*83 local
cases. Positive physical trace and negative altered equality.
All 1036 cells loaded, raw0 external, exposed data, no null
or forecast. Independently validate path logic by replaying a
physical deck constructed from the paths.
