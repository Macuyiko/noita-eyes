# Coloring fixed first-landing tables

For a fixed first-landing support B and observed (a,b,c), the mode
is forced: ordinary exactly when B[a,c] is present. Otherwise the
code for the emission must contain both a->b and b->c. Two maps
cannot share a first landing at any label. Thus all required edges
for an equality class, and all classes with a common required edge,
must have one code. Check the transitive closure before SAT.

The full fixed-B test assigns one color per edge of B. Two edges
must differ in color if they have the same source, the same target,
or are a->b and b->c with a != b and a->c also in B. Each degree-K
row and column uses each of the K colors exactly once. These rules
are exact for complete globally unambiguous code permutations. Pin
the colors of the first row in sorted order to remove naming
symmetry. For local checks also test for perfect matching at each
middle label, with the observed skip pairings forced.

Use the two full N942 controls on both their true tables and their
N963 projected tables, plus the two N963 Eyes tables at 17 and 37.
These are all exposed. Test all local constraints and archive
readable obstructions whether or not native recovery succeeds.
For locally surviving true tables recover without known colors or
input hints before attempting a surviving Eyes table. One 60-second
16-worker Painless run per eligible table, with a 90-second external
guard. Check the known true-table keys against every local
constraint and the native encoding. Audit any SAT model directly
by replaying all 1,009 emissions, checking all 93 equalities, and
explicitly scanning all state/input collisions and inverse steps.
Only a replayable full model is a witness. A failure on an N963
table is scoped to that table. No held-out prediction is claimed.
Coordinates are zero-based, header-inclusive and half-open.
