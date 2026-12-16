# First feasible local swap budgets

Use P4 and the retained seam from N426. Test swap caps
(2,3), (3,2), (3,3), and unrestricted involutions in each
case. The mandatory read-to-H swap counts toward the cap.
Use symbolic finite involutions for unrestricted and explicit
disjoint pairs for bounded cases. Require all raw before and
after map entries. Allow arbitrary resets. At most 15 seconds
per case; verify every witness with literal card arrays.
Positive N426 physical seam and bounded negative checked first.
Full 1036 exposed cells, raw0 external. Local compatibility only.

Total budget refinement. Test (1,3) and (3,1) to decide
whether fewer than five swaps total are locally possible.
Test (1,4) and (4,1) to see if all optional movement can
sit on one side. Same bounds, replay and exposed inputs.
Also test unrestricted E4 with E5 capped at one, and its
mirror, to determine whether either side must use extras.
