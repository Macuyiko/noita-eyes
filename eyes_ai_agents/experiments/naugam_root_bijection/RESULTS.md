# Root card-position bijection on unchanged direct states

N873 adds only a redundant root matrix P[card,slot] to N872:

```text
P[c,q] <=> initial_deck[q] == c
exactly one true entry in each card row and each position column
P[first_card,q] <=> H[root_edge,q]
```

Every old variable, operation, clause and physical state remains an exact
unchanged prefix. The existing root range/permutation checks remain too.
Every prior valid root uniquely determines the matrix; no input/card/slot
value is hinted or fixed beyond the existing first-input0 translation gauge.
This is propagation information, not a new key assumption or cipher recipe.

One-hot root position encodings already occur in N672/N673's different
projected card-position system. This tests the specific root channel on the
direct full-slot-state N872 encoding with UNKNOWN independent read positions,
common root reset, all first cells ordinary, no PT ties/cribs/language/nonce.
Universal no-doubles is assumed, not proved for Noita. No technique-novelty
or general speedup claim is made.

All41280 anchored tiny roots give EXACTLY the previous complete projected SAT
key sets. p5 all five S/D pairs include D0/S0 and double-negative cases, p7,
and the previous p9 unique nonmaximum-set source. Every known/returned clause
and full state/matrix readout checks. Native tiny SAT/UNSAT/SAT passes.
Independent auditor compares each actual new CNF's entire base prefix against
the immutable N872 CNF bytes, plus operations/heads/states and helper hashes.

| Case | Variables base -> new | Clauses base -> new | States |
|---|---:|---:|---:|
|29|55542 ->58007|320038 ->330130|262|
|83|648044 ->668545|3899780 ->3997222|830|

BYTE-IDENTICAL source87010029-card train261/reserve87 and source87020083-card
train829/reserve207, with the same keys, words, parameters and unknown masks.
Full known clause/state/matrix certificates checked BEFORE native fitting;
worker sees only read-only CNFs. First returned model frozen before comparison.
Strict gate requires exact anchored root, all training heads and all reserve
symbols; unused legal U bits may differ. Different compatible roots fail it.

| Source | Native | Resolution | Strict gate | Reserve correct |
|---|---|---:|---|---:|
| source29 | SATISFIABLE | 12.198176s | True | 87 |
| source83 | UNKNOWN | 604.010512s | False | none |

The full83 strict recovery gate has not passed. Actual Eyes fitting is not admitted by this calibration.

Same Painless16Kissat4.0.2/default diversification/Horde16CPU32GiB,
29=120native180outer;83=600native660outer, sequential83 only after29 passes.
No seed/settings/longer-run retry, OOM or external guard stop. UNKNOWN is
unresolved recovery, neither a cipher exclusion nor a compatibility witness.
Previously exposed comparisons: N87229=16.698594s exact,83=UNKNOWN602.980765s.
These single exposed timings are diagnostics, not independent replications
or a general solver/encoding ranking. Known certificates are not recovery.

The initial preparation attempt had one copied source83 path error after the
source29 known check, BEFORE ANY native SAT call. It was corrected to the exact
immutable original path and recorded in setup_correction.json. No model,
source, native budget or search outcome was changed by that setup correction.

Independent audit PASS covers complete tiny key sets, full old-CNF byte/operation/
state prefixes, matrix bijection/bit links/readout, known and returned clauses/
states, stationary replay, exact source bytes/reencryption, strict evaluation,
worker statistics, image/readonly mount/limits/hashes/native terminal records.
Audit PASS must be distinguished from each native strict recovery result.

No actual fit. Full1036 sole corpus loaded/hash checked, not truncated or
replaced by controls. All sources/data exposed; no blind historical prediction,
distribution-matched null, p-value, actual Noita PT/key/language/mechanism or
solution. Raw0-based/header-inclusive/half-open. Exact hashes in result/
preflight/audit JSON. Corpus SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_root_bijection/check.py
```
