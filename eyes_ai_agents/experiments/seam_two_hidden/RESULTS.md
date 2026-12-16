# N428. Two symbol-selected destinations at the seam

Allow two unread slots, with each symbol choosing one for its
mandatory swap. A second disjoint swap is optional. The shared
symbol immediately before the seam also has a destination.
It identifies the slot holding the previous emitted cards at
entry to the gap.

All three repairs admit local witnesses with two swaps per
side. Under P4 and the retained seam, the only feasible
destination pattern within this budget sends both gap cards
to the slot opposite the preceding symbol's destination.
P4_data instead sends E4's gap card to the previous destination
and E5's to the other slot. No pattern works with one swap on
either side. The one-destination cases reproduce the earlier
exclusion.

Every SAT witness was independently replayed against both
raw relative maps using literal decks and checked for two
disjoint swaps. The planted positive uses different destinations.
The result concerns local seam feasibility, allows arbitrary
starts, and does not assign destinations throughout the rest
of the panels. Full 1036 cells loaded, raw zero external,
all data exposed. No key or plaintext recovered.
