# N397. Self-inverse shuffles

An involution can be a product of disjoint swaps. When the same
symbol occurs twice, knowing a slot at the start of one occurrence
and the end of the other also constrains the two opposite endpoints.
Include both orientations of every known transition for that symbol.

All 32 full139 switches with a common reset remain open. Sixteen
get no new slot equalities, eight get two, and eight get 133.
The plain P4 and P4_data branches get none. The two P4 destination
variants each get 137. All four fixed-head branches retain their
matching-prefix state anchors. No branch reaches a collision.

The checker replays each new union and checks closure by partial
slot maps. It shares the existing builder for the equality groups.
The fixtures distinguish a physical swap from a three-cycle.
This only screens involutions with the given read hypotheses.
It supplies no complete shuffle, key or plaintext, and makes no
commutativity assumption. All 1036 corpus cells were loaded.
Raw zero was external and all data had been exposed.
