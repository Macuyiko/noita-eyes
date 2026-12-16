# Direct destination update: unchanged cipher model, new CNF

N872 replaces sequential conditional-swap muxes with direct destination clauses.
For unrotated child slot q, parent A, emitted card c, one-hot input selectors H:

```text
H[q]                  implies B[q] = A[q+D]
H[q-D]                implies B[q] = c
neither H[q] nor H[q-D] implies B[q] = A[q]
then rotate B right by S
```

For nonzero D the two selector cases cannot coincide (global exactly-one).
Parent readout establishes A[h]=c, so the partner receives c exactly. Every
other slot remains unchanged. D0 directly inherits A. Each output bit uses
one variable/five guarded clauses, rather than two mux variables/eight clauses.
This equivalence is algebraic, not an observation about Noita plaintext.

All other mechanics and hypotheses remain N870/N871: common arbitrary root,
static unknown independent read set on delta1 cycle, all first inputs ordinary,
one translation gauge first input0; no PT ties/crib/hints/language/free decks.
Complete emitted-card channels, root permutation and global mask retained.
Universal prevention of doubles is assumed, not established for the Eyes.

All48 local exclusive-head truth rows and41280 anchored tiny roots agree with
complete projected SAT root sets and an independent stationary-position replay.
p5 all five S/D pairs include D0/S0, positive/double-negative; p7 positive;
exact previous p9 nonmaximum-read-set fixture gives the SAME unique root.
Native tiny SAT/UNSAT/SAT passes. No smaller CNF was accepted without recovery.

| Case | Variables old -> new | Clauses old -> new | States |
|---|---:|---:|---:|
| 29 |93387 ->55542|433573 ->320038|262|
| 83 |1129693 ->648044|5344727 ->3899780|830|

Source JSON files are BYTE-IDENTICAL to N870870100/N871870200. Same root,
input words, unknown source read positions, training/reserve splits and
parameters. Both known full clause/state certificates checked BEFORE any
native fitting. Native receives only read-only CNFs, never sources/truth.
29 train261/reserve87;83 train829/reserve207. First model frozen before
comparison; strict gate requires exact anchored root, all training heads,
all reserve symbols. Unused legal U bits need not match.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
| source29 | SATISFIABLE | 16.698594s | True | 87 |
| source83 | UNKNOWN | 602.980765s | False | none |

Full83 recovery remains unresolved; the full capability gate has not passed.

Matched prior budgets/config: pinned Painless16Kissat4.0.2/Horde/default
diversification16CPU32GiB;29=120native180outer,83=600native660outer, sequential.
No native retry, seed sweep, warm starts, extra key/PT assumptions or guard/OOM.
The previous29 run took23.016051s; previous83 was UNKNOWN604.043541s.
Any timing difference is a diagnostic on these exposed cases, not a general
speed ranking or independent repetition. UNKNOWN excludes nothing and provides
no compatibility witness. Exact known certificates are distinct from recovery.

Independent audit validates immutable wrapper/oracles and untouched core
helpers/methods, every tiny root, all known/returned clauses and full physical
states, stationary replay, exact source byte identity/reencryption, strict
evaluation, worker counters, mounts/resource limits/image/native terminal
records and hashes. Audit PASS is not automatic full recovery.

No actual Eyes fit. Full1036 sole corpus loaded/hash checked, not truncated or
replaced by controls. All sources/data exposed; no blind historical forecasts,
distribution-matched null, p-value, actual PT/key/language/mechanism or solution.
Raw0-based/header-inclusive/half-open. Exact input/key/code/CNF/native hashes
in result/preflight/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_direct_slots/check.py
```
