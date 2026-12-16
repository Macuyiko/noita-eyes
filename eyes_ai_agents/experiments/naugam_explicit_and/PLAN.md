# Explicit partner-AND rows without discarding dense identities

Same frozen N846 dense all-binary N849 model and SciPy1.16.3/HiGHS1.8.0.
Keep every card at every state. For each edge/head i/non-output card a add:
z[a,i] <= head[i]; head[i]+parent[a,i+D]-z[a,i] <= 1.
The existing z<=partner row remains. Together these expose binary AND.
No new variables or key restrictions. The rows are redundant even for LP:
sum z=h and z>=0 imply z<=h; partner column sum1 and bounds on other z
imply z>=h+partner-1. This tests local inference, not a tighter feasible set.

Gate: same exposed848000/848001 p29/D12/rightS2/K14 common-reset controls,
261 train/87 reserve each. One zero-objective call each, old native engine,
120s native/180s actual-process guard, threads16/parallel=True/presolve on.
First physical root frozen before exact-key/87 reserve comparison. Both must
pass before any separately frozen83-card run. Stop after first failed gate.
No PT equality, language, hints, warm starts, resampling, objectives, seeds,
option sweeps or longer retry. Comparison is exposed-instance diagnostic,
not a general ranking or blind replication. Keep prior results unchanged.

Before29 enumerate all8 Boolean(h,r,z) assignments against AND inequalities.
Use unchanged N846 two unique7-card positives/two exhaustive corrupted
negatives with augmented model, same engine/options/10s tiny limits.
Check all known/returned flows and added rows. Stop on disagreement.

Corrected N851 direct-base launch/pre-fit PID identity probe. Monitor actual
worker from start:32GiB RSS/40GiB private/<8GiB available guards. Retain native
presolve/LP/branch counters and soft-limit overrun; configured16threads is
not proof of16 active branches. Full known source independently checked
BEFORE fit, absent from sanitized training-only request.

Audit unchanged base equations/bounds/variables and exact two rows per flow,
truth table/tiny roots, immutable sources, known/returned physics/products,
actual PID/resources/status and87 reserve. UNKNOWN not exclusion. Full1036
sole actual corpus loaded/hash checked, not fit/substituted. Raw coords0-based,
header-inclusive/half-open; benchmark87/29 split explicit. No83-card or actual
fit. Register outcome and run baseline verification.
