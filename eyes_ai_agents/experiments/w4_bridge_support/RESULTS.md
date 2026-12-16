# N441. Extra swaps required on the W4/E5 bridge

The retained repair gives a relative map from W4 to E5 at
raw states 67 and 66, and another at 71 and 69. Comparing
the two requires a change on at least 15 source cards.
The right map already applies before the shared W4/E5
seam update, so that shared update is outside this count.

The intervening four W4 reads and three E5 reads use at
most seven read slots. With two hidden destinations, their
mandatory swaps touch at most nine slots in total. The
difference of the relative maps cannot move a card from
outside the union of all touched slots. At least six more
slots must therefore be reached by extra swaps, requiring
at least three extra swaps across these seven updates.

The raw checker validates every changed-card witness and
all equalities on both supporting runs. The bound allows
independent starting decks and does not locate the three
extra moves within the interval. All 1036 exposed cells
loaded, raw zero external. No key or plaintext.
