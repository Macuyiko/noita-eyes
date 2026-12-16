# Pair-relation formulation, after failed labeled gate

The original labeled CP-SAT gate timed out on all three plants at ten
seconds; no target solve was performed. Preserve result.json unchanged.
Replace labeled colors and block permutations with a symmetric relation
on included eyes. Transitivity and exactly d-1 related neighbors per
included eye define equal-sized blocks. Exactly n eyes are included.
Every map preserves inclusion and pair equivalence in both directions.
This is equivalent to the original partial-permutation extension question:
the resulting partial injection of blocks can always be completed, as
can the within-block injections. No model parameter or data policy changes.

Compress pair variables by equivalences forced by maps before SAT. Use
Glucose4 with a ten-second interrupt per model. Repeat the same three
plants, then the same negative. Validate against an exhaustive small
partition oracle before target fitting. If plants pass, run the exact
same two target policies and all dimensions from PLAN.md. Distinguish
UNSAT, SAT and interruption. Check all SAT partitions independently.
No language fitting, cribs, predictive key or statistical claim.
