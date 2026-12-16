# N670: exact binary-loop projection

Same conditional D33/S8/K41 common-reset83card model, raw0 external, full
1036 raw/1027 retained corpus, three primary trimmed input-word hypotheses.
Retained t=raw t+1, entries untied. Start from frozen N669's physical-position
quotient, unary read-window constraints and intersected binary per-card
transition relations. Omit occupancy cliques: this is explicitly an exact test
of that necessary binary relaxation, not full physics and not a key search.

Existentially eliminate variables with at most two neighbours. Degree1 projects
its allowed values to its neighbour. Degree2 composes the two relations through
the variable's current unary domain and intersects any existing neighbour edge.
Save reconstruction records. Handle self-edges by their diagonal. This may
collapse parallel paths as well as degree-two paths/trees. Solve any remaining
core exactly with CP-SAT9.15.6755,16 workers,seed670,600 nominal seconds per case,
first assignment, no hints. Tiny oracles can use one worker. Save full native
progress logs and final branch/conflict/phase information. Do not change
parameters, word policies or fitting budget after evaluation. No selection.

Falsifier: elimination empties a domain/relation, or a certified core is UNSAT.
Native INFEASIBLE without independent certificate remains an uncertified result.
UNKNOWN is not an exclusion. SAT requires backward reconstruction of every
original quotient variable and independent replay of all original unary/binary
constraints. It proves the binary relaxation only. It must never be called an
initial deck, key, cipher witness, source recovery or plaintext.

Controls first:100 deterministic tiny arbitrary binary CSPs, including cycles
and K4 cores, compare exact enumeration over2/3 values and independent assignment
checks. Full previously exposed source668000 and667000: verify literal known
physical assignments before every elimination/projection and reconstruct any
returned assignment. Same budget/selection as target. No predictive recovery
gate because no physical key is inferred. Stop target on control inconsistency.

All target data exposed; full retrospective evaluation, no train/holdout fit.
Record corpus/source/key/code/model/plan hashes and coordinates. Independent
audit checks original quotient reconstruction and every SAT position assignment,
plus tiny exhaustive feasibility. Record elimination/core/relation sizes without
turning them into key entropy. Add ledger and run baseline verifier.
