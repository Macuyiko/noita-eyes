# Observed-path decoding at the minimum state count

Freeze each N582 state witness and form a code constraint graph.
Same source state and emitted eye force the same input and
destination state. Equal input must act as a partial permutation.
Use the two N577 policies and the combined N578 policies, all
previously exposed. If the frozen assignment is incompatible,
fit a replacement at the same state count. Use a SAT problem
with exactly the N582 duplicated eyes enabled and all tied
permutation and observed-path determinism constraints. Use the
first SAT witness without scoring. Then solve the code assignment
by deterministic saturation coloring and replay the resulting
table. Compare with the number of distinct destination eyes at
one state and distinct sources at one destination state, which
are lower bounds for that state assignment.

One binary SAT solve per distinct failing policy, at most 20.
No search over state counts or languages. The solver is Minisat
with a 100000 conflict budget, UNKNOWN preserved. Validate a
known compact reversible plant and detect an intentionally split
destination under a single source state and visible eye. Partial
table replay tests all transitions. Independently check per-code
bijection on observed edges and deterministic decoding with each
reset. No assumption on unused edges or total-table extension.

The frozen full policy fails at the shared E1/W1 sequence
81,21,19,0 at raw positions 29 through 32. Derive the additional
state requirement directly: divergence at the tied input at 33
requires different states at 32, and unique decoding carries
that inequality back across each identical eye. Verify this
chain from raw rows. Permit a second state also for eye 81
and repeat the same bounded solve on the full cases. This
tests attainability of the new lower bound, not more alphabets.
