# Universal no-doubles in the N28 two-deck update

Use the fixed 83-card Chaocipher adaptation from N28. Treat
some right-deck labels as active and allow every sequence of
them. A double is possible exactly when an active label has
an active clockwise successor. With the selected input at
offset zero, the right update cycles positions 3..42.
Enumerate the complete rotation-quotient occupancy graph
for active counts 2, 3 and 4, using backwards reachability
from configurations with adjacent active labels. Stop at the
first count with no safe occupancy. Larger safe sets would
give safe subsets. Control against literal deck updates on
small sizes and independently replay a route to adjacency.
All corpus values already exposed; no plaintext assumptions.
