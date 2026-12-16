# Cyclic drift of unread cards

After each emitted symbol, rotate all 83 slots by a stride determined
by the phase before the read. Additional permutations may move
arbitrary already emitted cards, including the current card. The
phase starts at zero and flips after emitting 27. Give the two
phases independent strides modulo 83. Read slots of each symbol may
depend on phase, with arbitrary separate reset orders for panels.
Also check the stronger requirement of a shared reset. Test full139,
P4, P4_data.

A first appearance at raw t is read from the reset slot plus the
accumulated drift. Same symbol and phase impose linear differences
between reset slots. Require consistency and no equal reset slots
for distinct cards in a single panel, or globally for common reset.
Budget all 6889 stride pairs by projective normalization (scaling
both strides and slot numbers by a nonzero unit preserves tests).
This is a necessary test. A connected inconsistent cycle or a slot
collision falsifies a branch. No random controls or prediction
split. Verify against planted same/different-slot and cycle fixtures.
All 1036 exposed cells, raw 0 external.
