# N693: independently encoded CNF and checked DRAT proof

Frozen before native fits,2026-11-12. Verify N692 native INFEASIBLE, do not
weaken its model. Exact same conditional68-label nine-card ordered-pair
representation, four trimmed equal-input hypotheses, arbitrary chart,
canonical stutter four types and compatible global coordinate-swap gauge.
All1036 corpus previously exposed. No recovered cipher/meaning established.

Independent direct Boolean CNF: one-hot first/second endpoint per label,
unequal endpoints, pairwise distinct ordered-pair encodings; three one-hot
bijective9card action matrices; one-hot choice of four canonical stutters.
For each observed edge, endpoint/action implication clauses enforce both
coordinates. No ORTools imports or CP-SAT model translation. This CNF is
necessary and sufficient for N692's endpoint semantics, including its gauges.

Use PySAT CaDiCaL195 with proof output, native defaults, no hints, one native
thread because this proof-producing backend is serial. This is independent
verification, not a reproducibility-based single-worker CP-SAT retry; N692
already ran16workers. Check generated DRAT using independently built upstream
drat-trim, source and executable SHA256 recorded. Certificate plus independent
CNF semantic audit required for exclusion; another UNSAT status alone is not.

Controls: eight exposed tiny N692 fixtures (5760 full-chart assignments) and
two exposed N692 full-size sources, unchanged. For sources, recover and replay
a complete68-label chart; also verify source truth satisfies all CNF clauses
after the permitted coordinate swap. Same backend/options and180second native
cap for controls and actual. All controls must pass before actual admission.
Tiny negative proofs must pass checker. A corrupted tiny proof must be rejected.
No blind or fresh evaluation claim; actual status already known from N692.

Native workers run in monitored child processes; wall-time cap180seconds each,
540seconds total native fitting, terminated child becomes UNKNOWN, never UNSAT.
Independent proof checker60seconds per proof; build/tool setup60seconds target.
Record complete DIMACS, decoded models, DRAT, logs, input/key/encoding/tool
hashes. Independent auditor reconstructs every clause from literal semantics,
tiny oracles, full source known-model satisfaction, actual raw windows and
68-component, all proof receipts and positive replay. Coordinates raw0-based,
header-inclusive,half-open. Soleactualdata/corpus.json unchanged. Ledger/verify.

Pre-full-size amendment:CaDiCaL195 exits -1073740791 after tiny_0 SAT despite
writing a model; this is a failed native run, not accepted calibration. Driver
and receipt preserved as cadical_driver.py/cadical_tiny_0.native.json. Use
Glucose42 with proof instead, same clauses/fixtures/gates/budgets. No full-size
fit or target CNF solve occurred before this change. Checker compiled from
unchanged upstream C source with Zig and -Dgetc_unlocked=getc for Windows I/O.

Second pre-full-size amendment:Glucose42 also exits -1073740791 after tinySAT
with proof enabled (3.12 olderPySAT instead reports bad proof-file descriptor).
Preserve glucose_driver.py/glucose_tiny_0.native.json. Do not accept failed
shutdowns or bypass them. Use ORTools9.15.6755 pure Boolean SAT with DRAT output,
presolve=false/linearization0/symmetry0/oneworker required by proof mode.
No integer CP-SAT encoding is reused. Boolean CNF remains unchanged, checked
against upstream drat-trim independently; a two-variable contradiction probe
produced a verified DRAT. Native175seconds reserves startup under180child cap.
All source/actual fits remain unrun before this amendment. This uses a different
encoding and external certificate checker, but the same solver library as N692.
