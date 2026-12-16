# N410. Common-reset shuffle orbits

A physical slot orbit is a set of positions between which cards
can move under the available shuffles. A common reset assigns
each card to one orbit for all panels. Every observed emission
from one fixed head therefore ties its card to the other cards
observed at that head.

Both P4 repairs and all 32 full139 switch cases force one orbit
containing at least 80 cards. The two repairs leave 27, 28 and
82 outside the forced component. The switch result allows the
two read heads to be in separate orbits, and joining them for
opposite double-swap pairings does not increase the bound.
Independent raw-coordinate graph traversal verifies all cases.
A planted deck with two separate piles checks the orbit rule.

Thus a model with only small independent piles cannot satisfy
these equality and common-reset assumptions. In the single
common-destination branch, every observed read head is in the
orbit of the destination. Since the body emits all 83 cards,
that branch actually requires one transitive 83-slot action.
These facts constrain possible shuffles without identifying the
generated group or a key. All 1036 cells loaded, raw0 external,
all data exposed.
