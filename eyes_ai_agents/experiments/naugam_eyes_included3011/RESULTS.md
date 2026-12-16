# Four planned Eyes cases are native UNSAT; fourth control recovers exactly

N863 completes the two independently proposed parameter pairs under both
first-symbol framings. Every case uses p83/K41, one arbitrary common root,
and no plaintext equalities, cribs, language or numeric-key restriction.

| Setting | First symbol external/body reset | First symbol encrypted |
|---|---|---|
| D33/rightS8 | N858 UNSAT123.341s; exact control | N862 UNSAT286.831s; exact control |
| D30/rightS11 | N861 UNSAT75.147s; exact control | N863 UNSAT208.993s; exact control |

All UNSAT results in this table are NATIVE SOLVER EVIDENCE. No checked UNSAT
certificate is established; N859/N860 verification remains unresolved. They
do not exclude other D/S, read sets or initialization rules, or identify a
historical cipher. No actual key, plaintext or language has been recovered.

N863: all1036 sole-corpus cells fitted, including the first symbol. Reset root
BEFORE raw0; emit deck[h],swap h/(h+30)%83,rotate right11. First symbols derive
panel body states, not nine free starting decks. Actual208.993158 native /
209.818 overall UNSAT. Full1036 positive control361.254631 native /362.046
overall SAT, exact original827000 root and all1036 positional inputs.

Control uses unchanged exposed827000 root/input words reencrypted atD30/S11
before fit. Actual/control lengths and prefix-path arrays match, all83 labels
and no adjacent doubles. Known assignment satisfies every3372038clause and
all1037 complete physical decks BEFORE either native search. This is a
capability control, not a null preserving every internal actual repeated run.
No p-value, blind prediction, reserved actual cells or model-selection claim.

Byte-identical N856/N862 encoder/oracle; both702982vars3372038clauses1037states.
Pinned16Kissat4/Horde16CPU32GiB600native660outer, same options/default
diversification.16worker launch15.43s/15.05s; actual7097048conflicts /
4977640924props/176510restarts/48825425decisions. Control16085157/
11629764439/426433/90824687. NoOOM/timeouts/guards/retries/parameter sweep.
Native containers CNF-only read-only, terminal/inspected/removed.

Independent audit PASS: exact source-root/input reuse and reencrypted rows,
full1036 corpus/header framing, labels/no-doubles/length/prefix paths, frozen
encoder/prior-audit hashes, every3372038 known AND returned clause and1037
known AND returned physical decks, exact root/all1036heads, reencryption,
native image/options/logs/limits/terminal states. Hashes in result.json/audit.json.

Scope inventory is a summary of retained N500 results, NOT a new scan:
both framings have148 maximum-window K41 necessary-screen survivors =74
reflection classes. Our matrix tests2 classes, leaving72 untested classes
per framing. More general smaller-window offset classes also remain open.
scope_census.py verifies original hashes/counts/reflection closure. The
separate N864 theorem addresses arbitrary maximum read sets without extending
these negative results to other parameters or all smaller alphabets.

Raw0-based/header-inclusive/half-open, fit raw[0:length], previously exposed
actual/source data. CorpusSHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

```text
uv.exe run --no-project python -B experiments/naugam_eyes_included3011/scope_census.py
uv.exe run --no-project python -B experiments/naugam_eyes_included3011/check.py
```
