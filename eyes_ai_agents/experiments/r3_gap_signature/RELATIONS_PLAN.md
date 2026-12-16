# Root-slot equations across trigger histories

For each trigger observation write root_position[label] =
initial_phase + origin[gap_history] modulo n. The origin is shared by
every occurrence of that history. Two captures with one history then
give an exact relative root-slot equation between their labels. Close
the equations transitively. A contradictory weighted cycle, or two
distinct labels forced to occupy the same root slot, excludes the tree
for any fixed trigger permutation.

Evaluate all saved N1171 and gap-projection trees with an independent
graph traversal. Test the same full relaxed search with an optional
rollback union-find enforcing those equations. Keep the improved safe
completion shortcut, the same bounds, parameter grid and physical
controls. This relaxation does not jointly embed all disconnected label
components in the root slots. A successful tree is still only necessary
compatibility. The shortcut remains sound because all future signatures
after separation can occur in just one phase and add no relative
root-slot equations. Keep capped outcomes undecided.
