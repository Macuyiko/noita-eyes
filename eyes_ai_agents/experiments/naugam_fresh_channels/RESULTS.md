# Proved fresh-output head channels on unchanged physical CNF

N877 appends only N876's logically implied head inequalities to N873. For
each row pair, stop at the FIRST reused label in either combined history.
Before that frontier, different CT labels imply different heads, so append
!H[left,t,h] or !H[right,t,h] for every possible h. Common fresh outputs do
NOT imply equal heads. No continuation/restart after reuse or PT-word ties.

N876's proof is independent of universal no-doubles. This experiment retains
the exact N873 unknown-independent-read-set Naugam model: common arbitrary
root, ordinary first inputs, direct full-slot states+root matrix, delta1,
no hints/crib/language/nonce/free decks. It does not test the entire broader
partner-function/shared-shuffle class of the theorem or drop any model premise.

| Case | Variables unchanged | Clauses old -> new | Proven inequalities |
|---|---:|---:|---:|
|29|58007|330130 ->330507|13 (377 binary clauses)|
|83|668545|3997222 ->4013324|194 (16102 binary clauses)|

Every original variable, operation, clause, state and root-matrix bit is
unchanged. No new variables. Independent audit compares actual CNF byte
prefixes against N873 and EVERY appended clause against a separate freshness
scan and selected-head IDs. Same41280 anchored tiny roots give exactly the
previous complete feasible-key sets (all S5/D0/S0/p7/p9, double-negative).
Known/returned clauses and literal/stationary physical states check, native
tiny SAT/UNSAT/SAT passes. Unknown read-mask completions are not extra keys.

BYTE-IDENTICAL exposed controls870100/870200, same root, words, masks,
parameters, training/reserve:29 train261/reserve87;83 train829/reserve207.
All known full certificates checked BEFORE native fitting. Worker sees only
read-only CNFs, never keys/words/masks/truth. Cuts use ONLY control ciphertext
and the proved rule, not known source heads. First returned model frozen
before exact anchored-root/all training-head/all reserve-symbol comparison.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
| source29 | SATISFIABLE | 5.328564s | True | 87 |
| source83 | UNKNOWN | 603.686021s | False | none |

The full83 strict recovery gate has not passed; actual Eyes fitting remains uncalibrated.

Pinned Painless16Kissat4.0.2/Horde/default diversification16CPU32GiB,
29=120native180outer;83=600native660outer, sequential83 only after29 pass.
No OOM/external guard, retry, seed/options sweep or model relaxation.
N873 previous29 exact12.198176s;83 UNKNOWN604.010512s. These are paired
diagnostics on exposed sources, not a general speed ranking/independent
replication. UNKNOWN gives neither compatibility nor an exclusion. Known
extensions and a successful audit are not unknown-key recovery by themselves.

No actual Eyes fit. N876 derives131 actual inequalities, but only controls
are fitted here. Controls have their own fresh-prefix structure/counts; they
are capability tests, not distribution-matched nulls or proof that actual
recovery would have the same difficulty. Full1036 sole actual corpus loaded/
hash checked, not truncated or replaced by fixtures. Raw0-based/header-
inclusive/half-open. No actual key/PT/language/mechanism/solution or p-value.
Exact source/key/code/CNF/log/image hashes in result/preflight/audit JSON.
Corpus SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_fresh_channels/check.py
```
