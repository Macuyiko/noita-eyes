# Exact short paired-return projections

Use the three full N950 window maps with their opening states.
For every matched repeated pair at distance 3 through 7, take
both copies of the interval including endpoints and all input
ties whose two state cells and output lie inside it. Enumerate
all associated literal skip modes, using the same full-trace
forced ordinary modes as N945.

Test each interval with a translated and nontranslated window.
Use the exact local normalized chord equations, all selected
midpoints, and, for translation, equality of adjacent rank
displacements. In the nontranslated case, require every
adjacent displacement difference to be nonzero. Reject a mode
assignment only when the linear equations force a distinct
label collision, a forbidden zero displacement difference or
two used nonzero inputs in a doubling relation. Record exact
mode tables and count rejections. Survivors still need one
global ring. Check the full two N942 plants as controls and
verify any new local result with a separate row-span test.

Verify explicitly the claimed H1 length-three return: if
nontranslated, skips must alternate sides and the two equal
inputs must be additive inverses. This is a model-conditional
constraint to be proved or dismissed by exhaustive mode tests.
No new cap search in this step. Use full exposed datasets,
zero-based/header-inclusive/half-open coordinates and hashes.
