# Independent necessary-domain diagnostic after full native runs

Original full search is complete and frozen: sources recovered; actual/control
native INFEASIBLE. This addendum does not change the model or original results.
Try a weaker necessary condition for an independent proof path, not a rescue.

For every label c let D_c be nonempty proper availability states. If c->d is an
observed bigram, some destination of c is available for d and unavailable for c.
Therefore D_d is not a subset of D_c. Each of four states admits at most37labels.
No chronology, common reset, edge-flow capacity, or input permutations needed.
This is a relaxation. A SAT assignment leaves the native full-model exclusion
uncertified. A native UNSAT alone remains uncertified as well.

Budget one CP-SAT16worker30s necessary test for actual/control, plus exact
supplied-domain checks on both physical sources. No extra source recovery
searches needed for this necessity proof. If necessary test is UNSAT, encode
the same necessary clauses in CNF, preserving cardinality, obtain a DRUP proof
with120s cap and independently verify it with the local pinned drat-trim binary.
If unavailable or timeout, record that limitation rather than call it proved.
No target fit, variant selection or significance claim; all data exposed.
Input/code/model/proof/checker hashes retained. Original full runs unchanged.
