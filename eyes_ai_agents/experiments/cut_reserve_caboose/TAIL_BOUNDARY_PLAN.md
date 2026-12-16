# Locate the retained-schedule extension boundary

Use the symbolic tail encoding and the same 58 seeds.
Find the furthest jointly readable depth by binary search,
advancing both tails equally and saturating W1 at its end.
Separately maximize E2 with W1 fixed at its end and maximize
W1 with E2 fixed at its end. Keep three seconds per seed.
A depth is infeasible only if every seed is infeasible.
Use one witness for feasible depths and freeze it before
measuring continuation.

Afterward remove the Caboose head equalities on the full
tails, while retaining the fixed move bits and a shared class
map, to see whether those ties are needed for the exclusion.
This diagnostic does not change the tested main hypothesis.
Record no more than one witness for a feasible case.
