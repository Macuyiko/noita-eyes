# Untested different constraint representation

N191's model is not excluded. Native MiniCard constraints may remove the
189720 threshold auxiliaries dominating the204162-variable CNF. Local pinned
pysat/solvers.py was read at Minicard.add_atmost/supports_atmost: it exposes
unweighted native AtMostK via pysolvers.minicard_add_am. No MiniCard native
instance or recovery fit was run; API presence is not runtime validation.

Candidate equivalent primary formulation: keep P/M/Z and recurrence/conditional
observations. P row/column and Z exactly-one become positive clauses plus
native AtMost1 constraints. Each M[t] receives native AtMost30. P permutation
and recurrence still imply conservation; no scalar counter threshold/equality
variables are needed. This is a representation change, not an assumed Noita
mechanism or stronger logical model.

For n83/T89 geometry the candidate has14442 primary variables,1282932 ordinary
clauses,257 native at-most constraints (166 P,1 Z,90 M). These are design
counts only, NOT a constructed native instance or performance result. Removing
threshold auxiliaries also removes their explicit propagation links; faster
solving or successful key recovery is unestablished.

Before use, freeze a new protocol and independently verify projection
equivalence with N189, including cap0/empty support/dummy/partial coverage,
tiny exhaustive native decisions and clean process deadline/kill/reap behavior.
Then fresh unknown-key decision sources/equal controls with declared budget.
No unproved MiniCard UNSAT or timeouts as cipher exclusions, no unchanged
deadline extension or rewriting N191's failed source gate.
