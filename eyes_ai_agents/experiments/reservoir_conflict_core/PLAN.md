# Smaller equality and branch certificate for N485

Use the independent N485 chronology/branch encoding. Track
each equality group and each branch check with an assumption
literal, initially keeping the 69 entailed hidden labels.
Find a solver core for full139 and both repairs. Greedily
remove groups and branches from the returned core with a
fixed decision budget. Then add a set of original groups
whose first-use certificates force all 69 hidden labels.
This makes the final equality subset self-contained, with
no hidden-label premise taken from omitted groups.

Recompute hidden labels from each retained subset and
re-solve with the retained branching checks. A timeout
does not support deletion. No minimum-size claim. All 1036
exposed, raw0 external, no language or prediction split.


The first multi-policy run proved its full139 subset, then
stopped before saving when the repaired-policy recheck did
not return UNSAT within its budget. The revised run uses
the initial core directly, fixes the reduced selector values
as assertions, and records each outcome, including UNKNOWN.
It does not run the costly greedy deletion loop.
