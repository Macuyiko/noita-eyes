# N728: compiled literal-array verification of the saved N727 proofs

Frozen2026-11-13 after N727 Python RUP checker times out on larger proofs.
N727's frozen verifier result remains incomplete; do not rewrite it as success.
No new SAT search, changed hypothesis, proof or CNF. Verify exactly the nine
saved actual DIMACS/DRUP artifacts, with independently regenerated CNF from
N727 proof_audit.py. Every original/proof hash must agree with N727 receipts.

New verifier: separately implemented array-based watched-literal RUP, compiled
by Numba, no calls into any SAT solver during proof checking. Clause database
only contains original clauses and already accepted learned clauses. Ignore
deletions (sound because accepted clauses remain entailed). Temporary negated
clause assumptions are rolled back after each RUP test. Require explicit empty
proof clause or initial unit contradiction. This checks deductions, not a second
solver vote. The original Python verifier is used only as a calibration oracle.

Budget: same500000lines/300s per proof including parsing/checking, four parallel
nogil verifier threads; compilation warmed on tiny fixtures before evaluation.
No budget escalation, proof truncation or retry of native key searches. Timeout
or malformed/nonRUP proof means that case is NOT certified. All nine must pass.

Calibration before saved-proof evaluation:256 random small CNFs, including SAT
and UNSAT, exhaustive truth assignments, Glucose proof generation and old Python
RUP comparison. Malformed proof/invalid empty clause must reject. All320N727
tiny semantic oracles and two full supplied physical positive clauses remain
required through the separate N727 semantic audit. This is verification only,
not unknown-key recovery or statistical control fitting.

Scope: exact SAME common-initial-board nine-card three-subset geometry and
four hypothetical equal-input words, all1036 solecorpus. Coordinates raw0based/
header-inclusive/half-open asN727. Conditional geometry rejection does not solve
Eyes, establish plaintext, reject generalXGAK, or identify which word is false.
Canonical-case coverage must be bound to independently audited N723/725/726
receipts; pure Boolean unsat is insufficient without those semantic checks.
Save checker/input/CNF/proof/compiled-library hashes/version and line counts,
independent cross checks, ledger and baselineverify.
