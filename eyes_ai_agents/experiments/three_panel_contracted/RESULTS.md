# N436. Contracted three-panel bridge

Left boundary maps identify many initial card positions before
solving. The contraction leaves 54 unknown starting-slot
components, down from 166 initially symbolic E5/W4 slots.
Only cards appearing in boundary constraints or bridge
trajectories need explicit positions. Other cards have no
cross-panel constraints and can fill unused positions if a
key is found.

The retained-seam bridge is otherwise unchanged. The formula
uses 243 assertions instead of 319. It returns UNKNOWN after
60 seconds, without a key. A tiny fixture is replayed and
the initial contraction is independently reconstructed by
graph traversal. A smaller formula gives no evidence of
compatibility. All 1036 cells loaded, raw0 external, all
exposed. No plaintext or key recovered.
