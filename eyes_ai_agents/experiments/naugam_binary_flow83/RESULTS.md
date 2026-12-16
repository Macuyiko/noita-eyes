# Full83-card binary flow fails the first planted recovery gate

N850: **UNKNOWN/time limit**, no key, no reserved predictions, no actual
Eyes fit. The first fresh full-size source is independently known valid.
The29-card recovery of N849 remains real but did not establish83-card
capability at this model/budget. Source1 unknown fitting is UNRUN under
the frozen stop rule. No cipher/parameter exclusion follows.

## Frozen model and data

Same exact N846 coupled occupancy/head/passive-partner equations, all
variables binary as in N849. p83/D33/rightS8/K41, common arbitrary root deck,
no PT-word equality, resync condition, language, numeric deck order, hints,
warm start or imported solver solution.

The sole1036-cell actual corpus is loaded and hash checked. First raw cells
are explicitly external in this model, leaving1027 payload cells. Both
fresh source seeds850000/850001 generate one random root and direct random
distinct sibling heads on that full payload-prefix topology, without
resampling or coverage repair. Source0 training is817 cells (708 unique
prefix edges), with210 reserved. All83 cards and41 heads appear in training.
Sources do not preserve every target repetition or hypothesized isomorph.
Benchmarks never replace the analysis corpus.

The worker receives only parameters and training CT. Root/source heads,
reserve data and known-truth vectors are absent from its sanitized request.
The only changes from the frozen29-card worker are the600s native budget
and a pre-build progress line. No actual fit occurs under this plan.

## Native result and scaling limit

| Quantity | Observed |
|---|---:|
| Binary variables | 7264597 |
| Initial occupancy cells | 6889 |
| Equalities / partner inequalities | 5024134 /2380296 |
| Model construction | 10.331s |
| Native call including wrapper overhead | 617.355s |
| External worker interval | 629.390s |
| Internal HiGHS reported total | 604.58s |
| Returned physical key | None |
| Completed branch nodes / LP iterations | 0 /0 |

HiGHS1.8.0 via SciPy1.16.3, zero objective, presolve enabled, threads16 and
accepted parallel=True. The600s limit is soft; the measured overrun is
preserved. No780s outer stop, memory stop, forced native kill or OOM occurs;
worker and supplemental monitors exit0 normally. No16-active-core claim.

Presolve progresses from6719156 rows/6572927 columns at7s to3663119/
4061348 at124s, then2797235/3647110 at486s. At504s it leaves2773267 rows,
3635966 binary columns and29602859 nonzeros. MIP/analytic-centre setup
starts at about570.6s. The final display at604.6s still has zero LP
iterations/nodes and no incumbent. This is not a pure presolve timeout,
nor evidence of substantive branch search. Most budget goes to model
reduction and subsequent initialization.

## Operational deviations and resource evidence

The original parent's Popen handle follows uv's small Windows launcher,
not the actual native interpreter. Its roughly5MB RSS counters are NOT
solver memory measurements. This was caught during the same run. Separate
handle-bound monitors attached to the actual existing solver PID56516
without restarting it or changing any model/options.

The supplemental native resource monitor records490 samples. Lifetime peak
working set is28523687936 bytes (about26.56GiB); observed peak private commit
is33555841024 bytes (about31.25GiB). Both remain below32GiB RSS/40GiB private
thresholds during native monitoring. The peak-RSS counter covers earlier
process lifetime too; early private-commit guard coverage is not claimed.
The parent monitored system available memory throughout, sampled minimum
19314954240 bytes (about18GiB), above its8GiB guard. No resource guard fires.

A separately attached native deadline monitor binds the780s deadline to
the actual interpreter handle, preventing the launcher-only outer handle
from leaving native work running. It attaches at native age262.65s and
observes normal exit at age628.79s. It does not terminate the process.
All three monitored execution handles are terminal; no run is left active.

The full known-source flow vector was constructed before fitting, but its
INDEPENDENT full-size check was performed after unknown fitting began.
That timing deviates from the plan and is recorded explicitly. All7264597
values satisfy the independent occupancy/flow interpreter with exact zero
residual. Source truth was never supplied to the unknown worker, and the
fit was not restarted after the check. No exclusion relies on this timing.

## Independent audit and implication

Audit PASS_WITH_OPERATIONAL_DEVIATIONS: both source keys/inputs/rows and
prefix topology independently regenerated,817/210 split and coverage checked,
immutable worker/model delta and sanitized request checked, all source0 known
flow values checked, native/launcher monitor differences and terminal states
retained, every input/key/code/log/resource file hash recorded. No unknown
primal exists to audit. No withheld-source or historical prediction is claimed.

Exact source0 key hash (compact JSON SHA256):
157ffec162fa10d2a2bd52f34a332b2c45a8e38384cb6e0e8d351c68b993bacd.
Training rows hash (compact JSON):
4a4307d877a98f7ef351d349c12d819fa3c57c70d8b789fc92842a0b22179f04.
Full source/input/key hashes for both cases are in audit.json.

The failed gate does not warrant an unchanged longer run. The representation
still carries every card at every state, including cards never read again
in a subtree. A separately proved/validated flow-specific liveness reduction
is a concrete possible encoding improvement; N835's prior position-model
liveness must be consulted before implementing it. No such reduced model
was fit here, and this failure is not relabelled a success.

Coordinates zero-based/header-inclusive/half-open, payload=raw-1. Sole actual
corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
All actual data/topology were exposed;850000/1 seeds were fresh and frozen
before generation. No mechanism, plaintext, language or historical key claim.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_binary_flow83/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_binary_flow83/check.py
```

The frozen parent retains its launcher-monitor limitation. The supplemental
watch/deadline scripts and PID-specific records preserve how the actual run
was observed; do not reuse that parent as a corrected process-tree monitor.
