# Exact root-assumption repair calibration

Neither estimated root was exactly repaired on the exposed controls. Actual Eyes optimization remains UNRUN, as fixed before the test.
The puzzle is unsolved. UNKNOWN or a failed recovery method excludes no cipher,
parameter choice, language or plaintext. N913 and N914 remain unchanged failures.

| Case | Stop | Cores | Last released positions | Master seconds | SAT seconds | Total search seconds | Exact recovery |
|---|---|---:|---:|---:|---:|---:|---|
| Uniform | TIME_GUARD | 2481 | 9 | 363.590 | 138.281 | 600.017 | False |
| Biased | TIME_GUARD | 2164 | 6 | 290.718 | 190.544 | 600.033 | False |

The new repair method encodes all physical swaps, then makes each of the83
estimated initial slot identities an optional assumption. An83-variable hitting
set master chooses a minimum-cardinality set of assumptions to release, subject
to conflict cores seen so far. Full SAT checks the remaining assumptions. A new
UNSAT core demands at least one further change within that group. Every initial
identity can change; none is treated as observed truth. There is no oracle
selection of the33 correct biased positions, frequency chart or plaintext tie.

Physical model:83 cards/D33/RIGHT S8/K41/common root/public first head in0..82.
Each full case has709113 Boolean variables/3400213clauses, including83new guards
and581guard-bit implications. The bare physical encoder/oracle are byte-copied
small N899 modules; no causal extension or old large framework was imported.
Workers receive only CT/CNF/schema/estimated root, not source truth. Initial
estimates are byte-frozen selected N913 roots (uniform2/83 correct, biased33/83).
Post-selection input-accuracy diagnostic, not a predeclared evaluation metric:
the initial roots virtually decode 50,421
correct inputs out of1036. This was measured after fitting, never fed to repair,
and independently replayed. A partially correct root is not recovered plaintext.
Both paired sources are exposed and coupled; this is retrospective repair
diagnosis, not a fresh end-to-end recovery test or blind prediction.

Search used pycryptosat5.18.0 with16threads and ortools9.15.6755 master16workers,
seed915. Cases ran sequentially in separate processes. Each had a nominal600
second cumulative search budget, including master calls and SAT, max4096rounds.
Each master call had up to5seconds; each SAT call had the remaining budget.
Native time checks can overshoot; build/load/cleanup are separately recorded.
No retries, core minimization, root-distance cap, after-result budget extension
or transferred solutions. Configured workers do not imply16sustained busy CPUs.

Every master response/log was saved. Independent audit counts master search
starts 2481,2164; this was
not merely a whole-run CP-SAT presolve timeout. Per-master branches/conflicts,
native SAT call times/status, response bounds and exact released sets remain
in fit0/native.json, fit1/native.json and master.log. Intermediate repair-set
sizes are not independently certified global lower bounds or wrong-position
identifications. Partial core sets can substantially underestimate changes
needed for a complete physical key; a feasible master set is not a cipher key.

Preflight exhausts all120root permutations for each of eight5-card cases:
SAT projections match literal physical legality, all eight minimum repair
distances match exhaustive enumeration, and every tiny core preserves every
valid root. Both full planted keys satisfy every guarded clause and every
stored physical board before full native recovery. Known assignments are
correctness controls, not recovery witnesses or hints.

Audit validates the581guard clauses, exact inputs/estimates/hashes, all native
assumption/core polarities and master selections, source-truth retention under
every full core, all terminal records and any returned SAT model against every
CNF clause and the complete physical trajectory. Full native cores were NOT
independently proof-checked. Source truth retention and tiny exhaustive checks
do not prove every full UNSAT claim. No certified family exclusion is asserted.
Native master optimality is likewise not a separately checked proof certificate.

Exact source/key/inputs/CNF/schema/known-model/module/code hashes are stored in
preflight.json, result.json and audit.json. Full sole actual data/corpus.json
(1036cells) was loaded/hashchecked only, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
It was not fitted, truncated or replaced. Allactualpreexposed; coordinates
zero-based/header-inclusive/half-open. Any actual admission still needs fresh
matching end-to-end controls, even if an exposed hybrid control succeeds.

Commands use uv.exe run --no-project --with pycryptosat==5.18.0
--with ortools==9.15.6755 python -B followed by prepare.py,run.py,check.py,report.py
in this experiment directory (use a new copy to reproduce terminal artifacts).
