# Orbit bounds without a common initial deck

Track a separate node for each panel and card label. Under a
shared shuffle key, every observed fixed read slot, including
each switch slot separately, ties its nodes to one physical
orbit. Distinct card nodes within a panel must occupy distinct
initial slots. A component thus requires at least the maximum
of its per-panel counts, irrespective of the reset permutations.
Run both repairs and all 32 frozen switch branches. Independently
verify the bound with graph traversal. Also compare omission of
one panel's equalities at a time, with the same frozen settings.
One scan per variant. Full 1036 cells loaded, raw0 external, all
exposed. No inference about the true key or statistical null.
