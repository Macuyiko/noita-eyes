# N191: runtime admission passed; joint source decision gate failed

All FOUR fresh full-size source views reach the joint unknown-key native
solve and time out at the fixed120s parent deadline. No key is returned.
The source decision gate fails; ALL actual/control fits are UNRUN. This is
not an exclusion of the IV/arbitrary-reserve model, a native UNSAT result,
a plaintext/language finding or a solution. Puzzle remains UNSOLVED.

## Runtime, correction and fixed budget

The N189 encoder and N190 process/validation code are BYTEidentical. The ONLY
worker change from preserved N190 is the logger formal parameter name to
event_name and its dictionary reference. Exact text comparison is checked
before preparation and independently afterward. No solver phases, algorithm,
model, cap or process deadline changed. N190's failed run stays unchanged and
registered; it is not relabelled as a successful admission.

Two setup issues also occurred before any N191 worker launch: a reused
provenance-path variable was a dictionary at final binding, then a strict
existing-job byte guard initially expected LF instead of the original Windows
CRLF serialization. Original preparation code and scope are retained in
prepare_before_path_fix.py/PREPARATION_FAILURE.md. Corrected setup validates
identical existing payload bytes, changes no jobs or seeds, and writes the
new input manifest. The intervening run command failed on missing inputs.
None of these setup commands launched a worker or consumed a cipher budget.

Pinned persistent Python3.11.14/python-sat1.9.dev17/Minisat22 plain solve;
launcher/base executable/solvers.py/native extension hashes are bound. No
Glucose substitution, proof logging, native conflict cap, hidden hint, retry,
extended deadline or source replacement. A full dataset is one joint solve
over ALL83 possible u, not a selected supplied-head query.

The120s parent deadline starts before Popen and subtracts launch time from
communicate's remaining timeout. It includes startup/encoding/loading/solve/
model extraction/serialization. On expiration the child is killed and reaped;
incomplete candidates are discarded. This is an enforced timeout policy,
not a hard realtime guarantee. Observed overshoots are recorded below.

## Passed runtime admission

Zero deadline launches no child. Spin1s and native PHP20into19 at1s are killed
and reaped, with the PHP SOLVE_ENTER marker present. The30s Boolean/tiny batch
finishes cleanly with exit0 in.31417seconds:64 six-variable Boolean cases match
all64-assignment oracles;32 degree4 IV cipher cases match exhaustive unknown
u/G/support existence (17SAT,15UNSAT). Returned tiny keys replay their full
raw panels and every clause. Every batch CNF_DONE/SOLVE_ENTER/name/order and
the final END marker is verified. Tiny UNSAT classifications are independently
exhausted; they are not native proof certificates for full-size data.

## Failed fresh full-source gate

Fresh191001/191002 sources have arbitrary83-card initial decks, arbitrary82
reserve permutations,30 random selectors, random IVs and iid active choices
at the original nine lengths. No seed/coverage rejection. Related global
views191101/191102 are not independent replications. Worker jobs contain only
prefix raw rows and n/cap/name/mode, with no true u/G/A, phases or suffix.

| View | Result | Requested seconds | Actual parent seconds | Exit / reaped |
|---|---|---:|---:|---|
| source0 | UNKNOWN_TIMEOUT | 120 | 120.003575 | 1 / yes |
| source0_global | UNKNOWN_TIMEOUT | 120 | 120.009529 | 1 / yes |
| source1 | UNKNOWN_TIMEOUT | 120 | 120.015589 | 1 / yes |
| source1_global | UNKNOWN_TIMEOUT | 120 | 120.014743 | 1 / yes |

All four have completed CNF_DONE and reached SOLVE_ENTER. Total requested
full-source budget480s, measured480.04344s. Post-kill native statistics/models
are UNAVAILABLE, not zero. The parent completes with exit0 while recording
the failed gate; child exit1 here is intentional timeout termination, not
an unreported successful key or evidence of a native crash.

The four jobs each contain204162 variables/2605283 clauses. Independent
source truth reconstruction verifies2054 original physical body cells and
ALL10421132 clauses across original/global supplied keys, matching exact
loaded CNF/observation hashes in the worker logs. That proves these are known
positive encoding instances, NOT recovered keys, uniqueness or decision
capability. No suffix metric repairs a timeout or the failed all-four gate.

## Independent audit and boundaries

Final checker imports neither encoder, worker nor source producer. It uses
the byte-bound N189 independent schema and separate key/physical replay
helper, reconstructs all RNG/jobs/runtime files, derives fresh true keys and
checks the old N190 failure remains unchanged. Seven damaged process/status/
input/stage/key/truth-leak artifacts are rejected. Parent and final checker
both have terminal exit0; no live worker remains.

The sole analysis corpus remains data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 cells. Worker prefixes contain679 body cells plus9 IVs, raw
full[0:floor(2*n/3)); t=fullpos-1, zero-based/header-inclusive/half-open.
348 suffix cells stay outside jobs. Actual data previously exposed. The
planned actual, first TWO N182 joint controls and N183 global relabeling
workers/CNFs are ALL UNRUN. No comparative score, p-value or model exclusion.

All input/true-key/code/loaded-CNF/process/native-file hashes are bound in
inputs, per-worker logs and report/audit. N50 and N184..190 outcomes remain
unchanged. Further work needs a different inference representation or new
identifying evidence; these four deadlines must not be extended afterward.

Commands:

```
uv run --no-project python -X utf8 -B experiments/iv_membership_sat_fixed/prepare.py
uv run --no-project python -X utf8 -B experiments/iv_membership_sat_fixed/run.py
uv run --no-project python -X utf8 -B experiments/iv_membership_sat_fixed/check.py
```
