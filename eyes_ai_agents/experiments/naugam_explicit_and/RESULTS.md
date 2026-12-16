# Explicit partner-AND rows pass both29-card recovery controls

N853: both frozen29-card source keys recovered exactly,87/87 reserved
symbols each. This is an exposed-source encoding diagnostic, not an83-card
recovery or a Noita key/plaintext/language claim. No actual fit was attempted.

The base N846/N849 dense all-binary model is unchanged: every card identity
remains at every state. Only two short inequalities per partner-flow bit are
added: z<=head and head+partner-z<=1. With existing z<=partner these expose
z=head AND partner. No new variables or root restrictions. Even the original
LP feasible set implies these rows, by head-flow sum and partner column
capacity. Their role is local inference/presolve visibility, not a tighter
relaxation or new cipher assumption.

| Exposed source | Dense N849 native | Explicit AND native | Reserved |
|---|---:|---:|---:|
| 848000 | 108.761s | 86.636s | 87/87 |
| 848001 | 38.580s | 37.527s | 87/87 |

External new worker times89.065/40.040s. Both new runs solve entirely in
presolve, zero branch nodes/LP iterations and exact physical keys. The first
is about20% faster on this instance; there are no repeated timing trials,
uncertainty estimates or general speedup/parallel-efficiency claims.

Case0 keeps322654 variables/238351 equalities, adds204624 AND inequalities
to102312 base partner inequalities. Case1 adds203840 rows. No dead-card
pooling, changed key policy, input-word ties, language, warm starts, source
key hints or imported solutions. All source/control bytes/splits remain
identical to N848/N849 (261 training/87 reserved per source).

SciPy1.16.3/HiGHS1.8.0, zero objective, all variables integer0..1,
presolve enabled, threads16/parallel=True,120s native/180s actual-process
guard. No cap, guard, retry or option sweep. No16-active-branch claim,
since both calls finish in presolve. The N851 direct-base/PID probe and
actual worker-handle resource monitoring apply from start. Both known
source flow/product checks occur BEFORE unknown fitting and are never
delivered to workers. First returned keys are frozen before87 reserve
predictions using original source input heads.

Independent audit PASS (about2.74s):

- All8 Boolean local assignments agree with z=head*partner.
- Two unique7-card positives/two exhaustive corrupted negatives pass;
  audit re-enumerates20160 tiny root keys and checks all feasible vectors.
- Every base coefficient, bound, variable and RHS is unchanged.
- ALL408464 added rows across the two29-card cases match independently
  reconstructed signed sparse coefficients/RHS, exactly two per flow bit.
- All four known/returned full physical flow vectors satisfy the independent
  dense interpreter and added products. Both returned vectors are integral;
  both integer-board training replays, exact source keys and174 reserve
  predictions match.
- Immutable sources, sanitized requests, pre-fit checks, native/PID/resource
  records and every relevant hash verified.

Full1036 sole actual corpus loaded/hash checked, not fit or replaced with
these benchmarks. All source keys/data already exposed by N848/N849; no
blind historical evaluation, statistical null or cipher exclusion. Coordinates
raw0-based/header-inclusive/half-open, benchmark87/29 split explicit.

This validates the new local representation enough to justify a separately
frozen83-card recovery gate. Its extra rows increase memory and may not
scale:29-card success alone is not permission to claim full-size recovery.
No unchanged longer83-card search is supported by this result.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_explicit_and/preflight.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_explicit_and/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_explicit_and/check.py
```

Exact input/key/code hashes in result.json/audit.json. Sole actual corpus
SHA256:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
