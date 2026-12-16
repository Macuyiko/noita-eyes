# Shared pool of unseen-card origins

Use N469's shared-reset, automatic no-double model. Ordinary
symbols have distinct fixed heads and fixed swaps. Exceptional
updates supply k arbitrary fixed transposition edges. All
possible starting slots for an ordinary head with three or more
first labels, except its own initial slot, are in the shared
pool of exceptional endpoints and ordinary partners of those
endpoints. Each exceptional edge contributes at most four
slots to that pool.

Compute the first-label sets of all nine Caboose columns.
For the columns with at least three labels, assume one
ordinary head per aligned column. Their sets require all
but one label per column in the shared pool. The minimum pool
size is a minimum vertex cover of the label-pair graph.
Test the same bound for full139, P4, P4_data with the four
frozen minimum covers, excluding selected groups from the
ordinary-head demands. Exact cover via branch and memoization;
small brute-force calibration and independent verification of
the disjoint Caboose certificate. Full 1036 exposed cells,
raw 0 external, no fit, null, or prediction split.
