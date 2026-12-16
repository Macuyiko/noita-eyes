# Shared swap-partner capacity with an arbitrary initial deck

Use a shared permutation at reset, fixed D,S and contiguous
head window. For each card independently require its exact
observed emission times. Before its last emission it can
stay, be read, or be swapped as a partner only as permitted
by the physical rule. A different card may choose a different
hypothetical head at the same time. Price each partner move
with a nonnegative integer weight at its time and panel.
Backward dynamic programming gives a minimum cost for each
possible initial slot. Minimum-cost perfect matching imposes
one common bijective deck across all panels.

A lower bound above the total time price excludes the
parameter tuple, because each physical move has at most one
partner. Start with unit prices. For 12 iterations, update
each price by sign(partner demand minus one), floor at zero.
Demand comes from reconstructing a minimum-cost assignment
and its independent trajectories. Freeze and retain every
price and any positive certificate. An open result is only
a necessary relaxation. Scope is N500 untied common-reset
survivors with maximal K <= 22, plus supplied D33 S8 K41,
both framings. No equality ties or language assumptions.
For each target run the same 12 rounds on a planted shared
deck at the same offsets and matching full panel lengths.
Check the shortest-path recurrence and matching bounds
independently, plus a planted valid upper cost. All 1036
cells loaded, previously exposed, raw header-inclusive.
