# N677: order distinguishes fixed-axis and displacement directions

Same conditional AGL(2,9) grid81 plus separate2 extras/four corrected trimmed
input/read-head hypotheses as N674/675, all1036 cells loaded, all data exposed.
All raw coordinates zero-based/header-inclusive/half-open, offsets1..L-1 only.
No cipher key/language/history fit; native joint-chart N676 remains failed.

New identifying consequence in normalized stutter(x,y)->(x+b*y,a*y):
axis direction is(1,0), displacement direction is(b,a-1). Order3 means a=1,
b!=0, so these directions coincide. Orders4/8 mean a!=1, so they differ.
Previous rank-one closure equated displacement trajectories to each other,
not to the fixed axis; N675 period completion did not add this equality.
Exhaustively verify all62 admissible normalized stutters and their full grid
permutations before target. This is not an unchanged closure retry.

For all84 N674 surviving axis/extra cases: shear/order3 completes20->51 as
in N675 and adds initial parallel equality between the full fixed axis and
the first displacement trajectory. Run frozen N626 closure,20000 proof-record
cap. A >9-point line is a certified branch exclusion. For orders4/8 reuse
unchanged N674 proof (same geometry for both), then check whether its inferred
direction equality already forces axis=displacement, contradicting the new
required inequality. Do not call unmerged directions proved distinct.

Batch600 seconds checked between cases; cap/unstarted UNKNOWN not exclusions.
Whole model excluded only if every axis case AND all3 orders are certified
negative. Surviving necessary closures are not affine embeddings or keys.

Controls: reuse8 exposed N674 known-coordinate affine fixtures at their TRUE
order class, same closure cap; check new direction fact and all generated
collinearity/parallel proof steps in supplied geometry. They are soundness
fixtures, not statistical controls or blind recovery. Independent audit rebuilds
corpus maps/cases, normal-form classification, all new/reused proof rules,
geometry seeds, direction-equivalence tests and exact terminal conditions.
Record prior/corpus/code/plan hashes, ledger and baseline verifier.
