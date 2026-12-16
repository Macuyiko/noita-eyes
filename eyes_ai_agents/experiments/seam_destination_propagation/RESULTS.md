# N429. Propagation of the two-destination seam rule

All three fixed-head repairs remain open when the N428 seam
destination relation is imposed across the full body with a
common starting deck and deterministic shared prefixes. In
P4 and the retained seam, no further destination equalities
are forced. In P4_data, two opposite-slot edges force one
additional same-slot identity. After propagation, each branch
has only one opposite-slot edge.

The independent checker verifies the raw seam constraints,
all final coexistence inequalities and no read/hidden overlap.
A two-color path and triangle test the propagation rule.
The disconnected destination components have not been assigned
to the two physical slots. Two swaps per symbol were used to
derive the seam relation, but the global closure does not
enforce the two-swap cap. Full 1036 exposed cells, raw0 external.
No global key or plaintext.
