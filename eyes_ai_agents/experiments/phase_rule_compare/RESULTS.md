# Comparing the clock, 27 and context phase rules

All 32 branches for each phase rule pass common-reset slot
transport, distinctness of the switched heads from fixed heads,
and the forced-adjacent-repeat check. This tests shared
plaintext-selected permutations and phase-dependent reads only
for the selected groups. There is no physical permutation key.

The clock's selected read-slot assignments differ from both
sparse rules in every branch, after normalizing the exchange
of switched slots. The 27 and mixed rules have identical selected
anchors in the eight partitions of cover [56,58,66,67]. Their
selected anchors differ for the other three covers. Even where
anchors agree, unassigned reads can still see different phases.

Across branches, the clock differs from the 27 rule at 18
distinct selected raw cells and from the context rule at 12.
The two sparse rules differ at 10. For example, the clock and
27 disagree at E3 raw 7 in some branches. These cells are
concrete places to compare recovered read slots if a physical
shuffle rule is independently identified.

The independent checker rebuilt the read assignments, replayed
all anchor and transport unions, and checked the terminal
collision, overlap and repeat screens. A fixed-head collision
control and the transport fixture passed. All 1036 exposed
cells, raw 0 external, with zero-based header-inclusive
coordinates in the report and body coordinates in the
transport traces. No prediction split. Hashes are in result.json.
