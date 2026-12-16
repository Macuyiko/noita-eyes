# Complete read/write channels recover both29-card keys in seconds

N856: both exact planted29-card keys recovered,87/87 reserved symbols each.
No actual Eyes or83-card fit occurs here. The same Painless configuration
and first source timed out at120s without these explicit position channels
(N855). This is an exposed-instance encoding result, not a general speedup
or historical-key claim.

| Exposed source | Native resolution | Overall container interval | Reserve |
|---|---:|---:|---:|
| 848000 | 3.915111s | 4.464783s | 87/87 |
| 848001 | 2.737624s | 3.310127s | 87/87 |

The exact N855 root, every selector/XOR/mux/state, all variables and all
base clauses remain unchanged. Added clauses say: in the parent the emitted
card c occurs exactly at its selected head; in the child it occurs exactly
at head+D+S. Forbid c at other positions. These follow from root permutation
and physical swap/rotation, not a plaintext-equality assumption or new key.

First source retains45762 variables, adds33408 clauses to183222 (216630
total). Second retains45595 variables, adds33280 to182553 (215833 total).
No variables, hints, warm starts, source selection or language model added.
The Painless container sees only read-only CNFs, not known valuations/keys.

Before unknown fitting: same5280 p5/p7 starting permutations reproduce
exactly N855's feasible key sets;24 gate truth checks and62 exactly-one
masks pass. All original clauses/gates/variables/states AND every added
parent/child/outside-window clause were compared exactly for all tiny and
both29-card circuits. Native Painless SAT/UNSAT/SAT preflights pass.

Same immutable N848/N849 controls: p29/D12/rightS2/K14,common root,
261 training/87 reserved, all data/keys previously exposed. First SAT model
is frozen before key/head/reserve comparison. Both returned roots equal
source truth, both training positional-head sequences match, every known
and returned CNF clause and full deck state checks, all174 reserve symbols
match. No alternate-model selection after evaluation. This is diagnostic
reuse, not blind historical forecasting or a statistical null.

Pinned N825 Painless/Kissat4.0.2 image/binary,16workers/default diversification/
HordeSat, Docker16CPU/32GiB,120s native/180s external guard. No limit, guard,
OOM or restart.16 workers launch at0.97/1.04s; reported CPU48.457237/28.494838s
includes parallel work but is not a16-fold-efficiency claim. Both containers
are terminal, inspected and removed. No solver-setting sweep.

Independent audit PASS: all5280 roots re-enumerated, exact baseline/added
clause comparison, native tiny model verification, every432463 known-source
clause and every returned clause, all523 states per known/returned pair,
immutable source bytes, mount/isolation, memory/CPU options, actual terminal
records, exact root/head equality and174 reserve predictions. Detailed input/
key/schema/CNF/log/image/code hashes are in result.json/audit.json.

The29-card gate now supports a separately frozen full83 recovery test of
this changed encoding. It does not establish83-card capability or Noita
compatibility. N855's failure and all MIP outcomes remain unchanged.

All1036 sole actual corpus cells loaded/hash checked, not fitted or replaced
by fixtures. Coordinates raw0-based/header-inclusive/half-open; benchmark
87/29 training/reserve per panel explicit. No mechanism/plaintext/language
or cipher-exclusion claim.

```text
uv.exe run --no-project --with python-sat==1.9.dev22 python -B experiments/naugam_slot_channels/preflight.py
uv.exe run --no-project python -B experiments/naugam_slot_channels/compare.py
uv.exe run --no-project python -B experiments/naugam_slot_channels/run.py
uv.exe run --no-project python -B experiments/naugam_slot_channels/check.py
```

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
