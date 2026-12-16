# N693: independent Boolean encoding agrees; full proof not verified

The direct Boolean model independently reproduces N692's native rejection.
It has1471variables and185624clauses. Both exposed full-size source controls
recover complete endpoint charts; the actual instance returns UNSAT in57.170
seconds including model loading,56.251native search time. It reaches search
at0.13seconds and reports1581580branches/722409conflicts. This is not a timeout.

However, the external checker REJECTS the full-size DRAT proof. The result
therefore remains an uncertified native rejection. No formal exclusion,
plaintext, historical mechanism or solution is claimed.

## Independent encoding and calibration

No integer CP-SAT encoding or ORTools model translation is reused. Explicit
one-hot endpoint variables, ordered-pair injection clauses, bijective action
matrices, canonical-stutter choice and endpoint implication clauses encode
the same conditional68-label nine-card representation as N692. Its four
equal-input hypotheses, arbitrary chart and compatible coordinate-swap gauge
remain unchanged. Actual maps come from the sole1036-symbol corpus, raw
zero-based/header-inclusive/half-open windows documented in PLAN/N692.
All target data, target status and control examples were previously exposed.

Four tiny SAT cases and four tiny UNSAT cases match the N692 full-chart
oracles. Each tiny UNSAT proof passes the external checker. A false empty-clause
proof for the satisfiable formula[1] is rejected. Both full-size controls pass
in3.287/2.806seconds wall time including child startup. All known source truth
assignments satisfy every emitted clause after the permitted coordinate swap.

The independent standard-library auditor derives literal indices separately,
reconstructs every clause from the semantic conditions, compares complete
clause multisets, validates canonical stutters, checks all positive models
and source truths, independently replays endpoint actions and reconstructs
raw actual map edges. It checks560102clauses across the11fixtures, plus hashes
and external proof receipts. Audit PASS is explicitly NOT proof acceptance:
only4tiny proofs verified; actual_proof_rechecked=false.

## Tool outcomes retained

Proof-enabled PySAT1.9.dev22 CaDiCaL195 and Glucose42 processes both fail during
tiny SAT shutdown with exit-1073740791. Older PySAT1.8.dev24/Python3.12 instead
reports a bad proof-file descriptor. No failed process is counted as accepted
calibration. Original drivers/receipts are preserved; no full-size PySAT fits
occurred. These setup failures are not cipher evidence.

The working route is ORTools9.15.6755 pure Boolean SAT, one worker because its
DRAT mode requires one worker, cp_model_presolve=false, linearization_level=0,
symmetry_level=0, no hints. This is independent encoding and checking but
NOT an independent solver library from N692. Every native call has the same
180second child-process cap/175second internal allowance; all terminate cleanly.
Total accepted driver run84.297seconds. Native logs and proof are preserved.

Upstream drat-trim C source is preserved unchanged and compiled with Zig0.17.1:
`zig cc drat-trim.c -O2 -Dgetc_unlocked=getc -o drat-trim.exe`.
The define maps an unavailable Windows unlocked-I/O call to its standard
counterpart. Two verbose-format warnings remain. Exact source/executable hashes
are in result.json. Source: https://github.com/marijnheule/drat-trim .

Actual proof:1824110lines,217865641bytes. Default checker rejects a RAT step
near proof line1822448 (modulo deletion errors),7.619seconds. Post-evaluation
diagnostic of the SAME proof with deletion information ignored (`-p`) also
rejects it, at line784667,55.230seconds. This is not an accepted alternative
validation; both failure logs remain. Neither the proof producer nor Windows
checker build is presumed correct merely because the tiny cases passed.

## Receipts and boundary

- Result SHA-256: `71f04eaf5f83401909ef18a29313a155e471181786d6f82e21abe34a04d72805`.
- Auditor SHA-256: `f40172e4a40e017fe144891156a5c382827126ea9e00b25a5e8c86b98e1863c9`.
- Actual CNF SHA-256: `1f0342aeddb24620ab698c92533b0ce14cf3f8318a8bd5d369bceec840163ca2`.
- Failed actual proof SHA-256: `d2e8b1365743be7322b2455f2435b687972449ef167ead6af0b3a1745716d27f`.

The independently audited encoding and second native rejection strengthen
confidence in the conditional result, but the requested certificate was NOT
obtained. A future verification attempt needs a concrete remedy for proof
production/checking (e.g. online checked LRAT or a different standalone proof
producer), not longer identical search or treating rejected DRAT as proof.
The main puzzle remains unsolved; no general XGAK exclusion follows even if
this conditional nine-card representation is eventually certified impossible.
