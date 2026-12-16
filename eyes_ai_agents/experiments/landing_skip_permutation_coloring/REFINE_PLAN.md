# Refit tables after forced code collisions

For both controls at 42 and the Eyes at 17 and 37, run the N963
balanced support constraints with additional learned clauses.
Every clause forbids the branch choices along a concrete chain of
forced same-code edges that ends in a repeated source, repeated
target, or forbidden two-step shortcut. For a shortcut require
the presence of its direct edge in the antecedent. The relation
depends only on the observed triples in the chain and the
specified first-landing bits. No class-to-input guesses are used.

Run the two exposed positive controls first and verify their true
tables against every learned clause even if anonymous refitting
times out. Require a locally conflict-free refit on either plant
before refitting the Eyes. Check Hall's condition on any table
that clears the same-code constraints. Stop at the first table
that clears those constraints, a solver result, thirty wall
seconds or 128 support proposals per case. Retain at most the
128 shortest new clauses each proposal, ranked lexically on
ties. Verify every cut by replaying its chain. A passing support
still requires a full coloring. A timeout or unchecked UNSAT
does not exclude any alphabet.
