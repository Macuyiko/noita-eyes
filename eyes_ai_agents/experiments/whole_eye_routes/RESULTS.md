# Hidden-slot routes keyed by one whole eye

Allow any destination lookup on the whole emitted eye, or
separately the whole previous eye. This is more permissive
than the one- and two-field lookups of N477. The first read
uses a distinct sentinel for the previous-eye case.

A route class must supply a release for every repeated card
placed into that route. This can be checked independently
of the other classes. It must also have at least one viable
initial hidden card. Such a card cannot emit before the
route's first use, including in any panel where the route
is unused. For a full key, the initial hidden cards of all
the classes must be distinct.

| Lookup | Eligible class counts, sizes 1 to 4 | Proved route upper bound | Minimum active heads | Replay routes |
| --- | --- | --- | --- | --- |
| Current eye | 0, 3, 26, 312 | 21 | 62 | 8 |
| Previous eye | 0, 0, 4, 56 | 18 | 65 | 6 |

The class counts include the individual initial-card condition.
For the current eye, the reciprocal minimum-size bound gives
21. The next packing decision returned UNKNOWN and leaves
that bound unchanged. For the previous eye, an independently
checked packing exclusion reduces the bound to 18. The
listed witnesses use distinct initial hub labels and reproduce
all 1027 body eyes. The search does not establish that their
route counts are optimal.

The only current-eye singleton classes allowed by return
constraints alone are 0 and 27, precisely the two values
with no within-panel repeats. Neither singleton has a viable
initial hidden card under a shared reset. Their rarity thus
permits a special return rule, but is insufficient for a
standalone destination in this architecture.

Independent enumeration, packing and encoder checks passed.
All 1036 cells were exposed, raw 0 external. No equality
hypotheses, language mapping, prediction split or identified
cipher. Inputs and programs are hashed in the result files.
