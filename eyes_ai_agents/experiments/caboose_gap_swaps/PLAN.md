# Physical two-swap Caboose bridge

Keep the N472 24 matched columns and both gap placements.
Equal input symbols use equal read heads and share position
permutations. At the seam, represent the four decks in a shared
slot coordinate. Matches before the gap identify the slots
of paired card labels at entry, and matches after it identify
their slots after the inserted moves. The surrounding shared
update word is cancelled in each comparison. Initial seam
decks are otherwise arbitrary and independent.

The two inserted W1 reads use fixed heads and swap each head
with an unread partner. Both W1 copies use the same two moves.
Test same inserted symbol, distinct symbols with one shared
partner, and distinct symbols with two partners. Separately
test the legacy tie W1 raw51=E2 raw56. At the early boundary
this binds the first inserted head to the E2 seam read. At the
late boundary it is already among the pre-gap equality pairs.

Twelve cases, five solver seconds per case. SAT is only a
bridge witness, verified by direct physical replay. UNSAT is
limited to these seam premises. Independent direct proof for
the early repeated-symbol case and planted replay. All 1036
exposed cells, raw0 external, no prediction split.
