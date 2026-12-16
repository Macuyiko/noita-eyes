# Synchronized prefix loads for the reservoir

Use the same head constraints and candidate active slots as
N484. For a shared ciphertext prefix, a read at head h must
load the card requested at the next use of h in each suffix.
When two suffixes demand different cards, block the combination
of these heads and absence of intervening h reads. Repeat until
agreement, UNSAT, or 45 seconds per policy. Test full139 and
both repairs with no head count cap beyond the 14 candidates.

For a consistent assignment, replay one shared-prefix table.
When no suffix ever reuses the head, choose a hidden card with
no future emission in any suffix. A replay failure leaves
physical feasibility open. Audit every resulting key by forward
and inverse replay. Compare repeated two-eye contexts as a
separate check. All 1036 exposed, raw0 external, no holdout.
