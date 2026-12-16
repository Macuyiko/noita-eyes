# A common clock cannot supply the missing movement

The common-reset first-appearance constraints reject all 6,889
phase-dependent cyclic stride pairs under each of full139, P4 and
P4_data. In the separate-reset screen, both representatives with
zero phase-zero stride fail. The 83 ratios with nonzero phase-zero
stride show no within-panel inconsistency or forced reset-slot
collision in a connected component. That screen omits placement
of disconnected components and cross-panel read-slot constraints,
so the ratios are unresolved. A planted graph check distinguished
a consistent edge, a reset-slot collision and an inconsistent cycle.

A direct certificate extends the common-reset result beyond cyclic
drift. E1 and W1 both have phase zero throughout the lead-up to
raw 34. Both then emit a card for the first time, 51 and 26
respectively. Their common equality group requires the same read
slot in this phase. Suppose each update uses any common slot
permutation depending only on time and the phase history, plus
arbitrary shuffling of already emitted cards. The accumulated common
permutation at raw 34 must send their distinct initial slots to
distinct current slots. The same argument works at raw 35 and 36.
Independent raw checks reproduce the three contradictions under
all three policies. It is enough that the common permutation has
the same cumulative action in those two histories. Motion depending
on which other symbols were emitted can evade the certificate.

All 1036 cells were loaded, raw 0 external, with zero-based
header-inclusive coordinates. Inputs were exposed, and no
prediction split or key was evaluated. Hashes in result.json.
