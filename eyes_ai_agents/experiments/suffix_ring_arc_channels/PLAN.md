# Arc orientation propagation for the exact N933 ring

Keep all 93 inside-window equalities from N933. For a clockwise arc
from a to c, use rank difference plus 83 times a wrap bit. Subtract
the Boolean saying whether the deleted middle label is inside the arc.
Use all-different ranks on the active labels, anchor their smallest
label at rank zero and complete the inactive slots only after solving.

Add all N935 modular dependencies on the omission bits. For rows with
centered coefficient L1 below 83, the weighted omission sum is exactly
zero. If the corresponding rank rows cancel over the integers, also
enforce that the weighted wrap sum is zero. Add N935 sparse collision
inequalities with at most 12 nonzero coefficients and L1 below 83.
Add N938 forbidden local orders over the same rank comparison bits.
These channels must leave every physical solution admissible.

Both previously exposed N927 controls and the complete target are
loaded. Both known keys must pass a fully pinned model and exact
physical replay before any unpinned run. Verify the linear certificates
and tiny-ring arc formulas independently of the solver. One unpinned
CP-SAT 9.15.6755 run per control, 16 workers and 25 seconds each, seed
939. Only if both return replayable witnesses run the target for 40
seconds with identical worker/seed settings. Record exact planted key
agreement separately from compatibility. An unverified infeasibility
or UNKNOWN gives no new exclusion. No tuning or retries.

All datasets and equality hypotheses have been exposed, so there is
no blind prediction. Hash input, model, code, key, witness and log.
Use zero-based, header-inclusive, half-open coordinates.
