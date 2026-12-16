# Skip locations forced by cross-parity matched repetitions

In a contiguous tied window let D_i be right rank minus left
rank at aligned position i. Equal inputs give D_i-D_(i-2)
equal to the input times the signed difference of skip bits.
If a window is not translated, every adjacent D pair differs
by N950. For a repeat shared across parity at i<j, D_i=D_j.
Then there must be a relative skip on each of the parity
paths between D_i and D_(j-1), and between D_(i+1) and D_j.
Record the exact raw intervals and relevant mode variables.

Use the full Eyes and both exposed N942 plants. Verify the
inequalities directly against the control states using the
generating ranks. Test the independent translation cases
(none or exactly one translated window) with the N946 mode
tables and N950 implications, and add the new necessary
interval clauses. Compute the minimum number of distinct
skip flags for each case using a 10-second CP-SAT 9.15.6755
run, 16 workers, seed 951. An exact infeasibility claim
requires independent direct verification or a checked proof.
Any feasible result is a Boolean relaxation only. Do not
rerun the prior cap-seven solver. Coordinates zero-based,
header-inclusive and half-open. Exact input and code hashes.
