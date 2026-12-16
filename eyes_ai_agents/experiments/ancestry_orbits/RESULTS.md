# Pile sizes with lagged swaps

The 135 tested branches are no swap and lags 1 through 134.
Larger lags cannot affect a read in the observed corpus. Every
branch and each tested equality policy forces a pile of at least
79 of the 83 slots. Four branches force a single pile of 83.
This rules out dividing the underlying permutation into several
small independently shuffled piles. The lagged swap itself
was permitted to cross pile boundaries.

For a read, factor its location as the image of its ancestral
slot under the cumulative pile-preserving permutations. An emitted
card swap exchanges the ancestors. The cumulative permutations
preserve the pile of each ancestor. An equal symbol and phase
therefore require both ancestors to belong to one pile. Taking
the connected components of these required joins gives the
lower bound. Components need not be actual piles.

Lags 3, 4, 5, 11, 17 and 19 also fail for arbitrary slot permutations
when their updates depend only on emitted eye, phase and time.
Aligned E1/W1 reads in a shared emission interval would require
the relative permutation to map one ancestral slot to two distinct
ones, or the converse. In each witness, the intervening emissions
and phases match, so the common intervening permutations cancel.
Other lags remain unresolved by this partial-bijection check.

The independent checker recomputed all components by backward
ancestry and a graph traversal and checked each collision witness.
All 1036 exposed cells were loaded with raw 0 external, common
reset, and zero-based header-inclusive coordinates. No key or
prediction was evaluated. Hashes are in result.json.
