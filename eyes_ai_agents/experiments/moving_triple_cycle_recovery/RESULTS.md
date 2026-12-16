# N724: global relative-card power counts

**INCONCLUSIVE_NO_EXCLUSION. No actual key, chart or plaintext recovered.**

Same N721 full1036 moving-triple model and four hypothetical input-word ties.
The geometric master now uses the N723 exact induced-cycle completion types:
for each relative card permutation p, compute p^d for d1..9, count fixed
cards of every power, and require the corresponding count vector for one
permitted type. These are logically necessary global constraints, not a new
construction or assumed plaintext. All inputs previously exposed.

One geometry is not a physical key. Same complete4320-frame replay and maximum
eight full charts per phase as N721. Its inactive-filler completion limitation
is intentionally preserved, not repaired after evaluation. No cap/UNKNOWN
excludes. Corpus sole data/corpus.json1036; raw0based/header-inclusive/half-open.
Four input-word hypotheses E2[40:71)~[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50). No header function established.

## Results

|Phase|Status|Phase seconds|Search starts (s)|Branches|Conflicts|
|---|---|---:|---:|---:|---:|
|actual|UNKNOWN_NATIVE|180.809|3.67|1117029|7124|
|source_0|UNKNOWN_NATIVE|180.621|3.6|1568596|9507|
|source_1|UNKNOWN_NATIVE|180.564|2.27|1381609|7403|

Seed724,16workers,no hints/default presolve, nominal180s per actual/control
phase including validation. Both exposed N718 full physical sources unchanged;
each control's cycle types derived by the same exact rule, without its true key.
They contain less stutter fixed-point information than actual (N723), so timing
differences cannot be attributed solely to this encoding. Driver 547.756s.
Both unknown physical recovery controls passed: False.
No runtime escalation, hidden language objective or exclusion from timeouts.

Preflight16 n5fixtures8SAT8UNSAT,30supplied full-card-cycle charts and both
full physical supplied-source chart bindings PASS. Supplying truth validates
bindings only, not recovery. Independent audit checks all allowed type tables
through cycle-index inventories/packing, output action power counts, raw token
maps, native diagnostics/hashes and complete positive forward/inverse physics.

Two pre-evaluation implementation issues were corrected before any actual or
unknown-control search: a local list shadowed the fixed-chart parameter;
a preflight assertion incorrectly assumed the full triple-cycle inventory
uniquely identifies the card cycle type. Distinct card types can share that
inventory. The corrected test still requires all30 supplied-chart output
actions to have their exact generating type; model semantics were unchanged
by that assertion fix. Historical N721/N723 receipts remain unchanged.

Exact input/model/code/key/log hashes are in result.json/per-fit receipts.
Result SHA256 `d7a15142e4916e093fa49d8bf66434bf8646c0272f28966ef2614e5f6f5aa6e1`; auditor `a64016cf3ff9d4f7b1e0fbd998899fc979d6b6eb4f2f0e4867eaeb8ed46c881e`;
independent cycle-audit helper `655c357b290437d8b7884ff4b14a3efdabe4759be88e5b9b50819ae8603b1e95`.
The helper is small current-workspace code; no old workspace code executed.
Read PLAN.md for the pre-evaluation model, budget and gate. Commands:
`uv run --no-project --with ortools==9.15.6755 python -B experiments/moving_triple_cycle_recovery/run.py`
and stdlib `audit.py`.
