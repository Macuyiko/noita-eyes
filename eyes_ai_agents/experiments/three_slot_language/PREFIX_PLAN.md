# How much alphabet remains under shared-plaintext openings?

Use the same frozen full N1003 physical witness and the same five free
panel leaf permutations. Introduce no letter or language assumptions.
For equal plaintext positions, require equal fixed meanings after the
permutation, permitting homophones. Maximize the number of distinct
meanings among the 37 seen codes. Count connected components as an exact
check of any solver witness. Rank component names canonically to remove
renaming symmetry.

Try three frozen equality hypotheses. Require equality over every
literal common opening starting at raw 1. Then also require equality
through the four registered post-divergence runs in E1/W1 and E4/E5.
Finally inspect the already fixed four anchor panels alone, without any
free-panel equalities, using their literal common openings. In all cases
the observed ciphertext equality and the hypothesized same plaintext
are distinct. Report the maximum proved by the solver or its interval
if capped. Use 16 workers and 15 seconds per case, with independent
union-find for fixed and witness charts, a tiny exhaustive permuted
oracle, and a physical replay of every saved permutation. Full 1,036
previously exposed eyes, no historical key or holdout claim.
