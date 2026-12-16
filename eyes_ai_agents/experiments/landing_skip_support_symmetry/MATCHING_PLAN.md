# Extend each forced component to a full permutation

Use the true planted supports, the locally valid N964 refits
for both plants, and the N964 Eyes refits at 17 and 37. Use
the same N964 forced same-code components with all 93 ties.
For each separately, pin every edge in the component and
remove all other edges in its occupied rows and columns.
From the remaining rows and columns remove edges that
form a forbidden shortcut with a pinned edge. A complete
code permutation would give a perfect matching in the
remaining bipartite graph. A Hall failure certifies that the
fixed support cannot be colored, without assuming a ring.

Test every component, including single edges, on each fixed
table. Use one deterministic matching attempt per component.
Check that both true planted tables pass and explicitly
verify their known permutations on the same graphs.
Record all failing component Hall sets and test positive
matching paths. This remains a necessary test since two
unpinned edges in a matching may form a shortcut and
separate matchings may reuse the same support edge.
All data were exposed and retain the same raw coordinates.
