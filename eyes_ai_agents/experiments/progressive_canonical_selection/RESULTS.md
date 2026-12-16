# N163: canonical selection passes first fresh pair, fails second

**The overall supplied-phase component gate fails.** The revised prefix-only
ranking recovers the exact q and S and all348 suffix codes on the first fresh
source and its relabelling. It fails the next source/relabelling, even with
true phases supplied. Per protocol, the remaining four workers are unrun and
actualfits0. This is not a cipher-family exclusion or blind full-key recovery.

The new rule removes only unused members of each profile's input setS before
ranking by(errors,effectiveK,q,beta,S). It preserves decoded codes and prefix
violation count. The original N162 native fitter, budgets and declared-K
selections are retained unchanged in each artifact. No frozen N162 failure is
relabelled as success; sources and keys here are new.

| Pair / source support / case | Initialization | Prefix errors /688 | Effective K | Correct q /83 | Correct suffix codes /348 |
|---|---|---:|---:|---:|---:|
| 0 /26 /original | Fourier | 0 | 26 | 83 | 348 |
| 0 /26 /relabelled | Fourier | 0 | 26 | 83 | 348 |
| 0 /26 /original | random | 0 | 33 | 1 | 2 |
| 0 /26 /relabelled | random | 0 | 26 | 83 | 348 |
| 1 /37 /original | Fourier | 91 | 37 | 1 | 2 |
| 1 /37 /relabelled | Fourier | 92 | 37 | 4 | 19 |
| 1 /37 /original | random | 94 | 37 | 1 | 2 |
| 1 /37 /relabelled | random | 90 | 37 | 5 | 18 |

Pair0's selected Fourier candidates originally had declared support sizes35
and28; prefix canonicalization removes9 and2 unused members respectively.
The random relabelled candidate had declared33, reduced to26. Selection never
reads truth or suffix. Both workers completed/froze before each pair's evaluation;
pair1 launched only after pair0's independent PASS receipt. This turn follows
the prescribed unblinding order, unlike N162's documented timing deviation.

The two pairs differ in source keys, support, draws and cardinality. This is
not a controlled causal study of26versus37 or a population recovery-rate estimate.
Each relabelling is equivalent to its original, not an independent statistical
negative/replication. The ablation arms have equal fitting/selection budgets,
but random initial orders and numerical ties need not be relabelling-equivariant.
The second source has a known cost0 true key, which the finite optimizer missed;
no global minimum, incompatibility or language conclusion follows.

## Budget and audit

All8 sources were generated before fitting using the frozen seeds163001..4
and conjugates163100..3; no coverage/recovery conditioning or retries. Worker
inputs contain688prefix cells and deliberately supplied truebeta; q/S/codes/
trueK/source seed/suffix348 are withheld from workers. Every actual source
retains all1036 cells. Native fitting is unchanged:41Fourier modes vs41random
orders, all37support sizes,32sweeps,48544assignments/arm. Four completed workers
total388352 native assignments. Native times42.5455997,41.6357636,43.7535022,
42.7652177seconds; no600s cap. The second pair's workers overlapped, so these
are execution measurements, not a controlled timing comparison. Canonical
selection adds1517 finite no-fit candidates perarm.

Independent checking imports no NumPy/fitter. It verifies all12136 saved last
whole-q assignment duals, totaling81602464 inequalities, and all saved final
states, histograms, initial Fourier/random orders and canonical selections.
Earlier native sweeps/calls are not independently dual-certified. The old
mechanical fixtures are explicitly reused:32tiny assignment cases and16n7
complete-period supplied-key plants,48modes/672physical cells. New canonical
fixtures cover496 support-deletion cases. All8 fresh sources/RNG keys and8288
physical-wheel source cells are independently regenerated; all eight prefixes
happen to cover83raw labels, without conditioning. Three damaged actual
selection/input artifacts perpair are rejected. Repeated fixture/source checks
across pair audits are not extra independent tests or replications.

Source SHA256:
`0c609432a800921685bcd1b27a3042d9dad7c56610dacb90386f5b2d5d9098b0`.
New-rule engine SHA256:
`484bc7db5247c08d55f9cf707a6da8937216b1124f2a56ebb050b005dfef4d36`.
Pair audits bind complete input, helper, code, selected-key and dual hashes;
aggregate audit.json binds both pair receipts. No native helper, protocol,
source, input or ranking change after evaluation. Failed gate retained.

Preparation and workers used uv Python with NumPy/SciPy; check.py and finish.py
used stdlib-only `uv run --no-project python -X utf8 -B` under this experiment.
Original pair0 session85642/conjugate35597, pair1 sessions69869/55607, and pair
checkers2669/86666 all completed terminal exit0. No live jobs or timeouts.

Full sole actual corpus data/corpus.json unchanged, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions zero-based/header-inclusive/half-open. All actual target data was
previously exposed; no untouched target evaluation or target plaintext prediction.
True panel offsets are still unavailable for Eyes. No mechanism, historical key,
language, plaintext meaning or puzzle solution is established.
