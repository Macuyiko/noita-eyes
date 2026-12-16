# Four-input prefix search

The first pass exhausts triples but reaches its node cap
on four-input cases. Before the follow-up freeze the same
E1 raw[1:21) prefix and all 66 safe four-input occupancies.
Use an iterative compiled search with an independent state
layout and a 30M-node cap each. No extension of a prefix
witness is claimed unless separately replayed. Compare
counts on small searches and run a known-key plant.

Also include any triple whose first-pass prefix search
reached its cap. The larger cap applies identically.

Follow-up for full replay. Use the same compiled DFS over
the complete shared-reset prefix tree for every case whose
first pass did not resolve it. Cap at 30M nodes per case.
Check against exact Python counts at slot 37 before target.
