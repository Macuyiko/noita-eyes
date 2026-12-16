# Pile sizes for a shuffle plus lagged swap

Use read-before-update, a common reset, and one read slot per
symbol and 27 phase. After each read optionally swap the emitted
card with the card at a fixed lag, if available. In addition apply
a position permutation preserving each of an unknown collection
of disjoint piles. The swap may cross piles. Track the initial
slot lineage separately from the pile-preserving permutations.

For every full139, P4, and P4_data group/phase, join the ancestral
labels of its reads. A component requires one pile containing
all its labels. Enumerate lag 0 (no swap) and all positive lags
which can act before the last read. Also inspect same-depth
aligned runs of identical emitted values and phase with equal
group reads. If position permutations are chosen only by depth,
emission, and phase, the equality group requires a partial
bijection between ancestor labels on such a run. Include the
first differing emission when its read is also tied. A collision
excludes the lag even without a pile size assumption.

Exact budgets: all useful lags, all three equality policies and
all pairs of panels at the same depth. Independent backwards
ancestry and graph traversal for the minimum-size cases and
collision witnesses. No fitting, random controls, or prediction
split. All 1036 exposed cells, raw 0 external.
