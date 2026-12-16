# HiGHS1.16.0 dense-flow recovery gate before another full83-card run

Reason to reopen solver substitution: official release v1.16.0 (2026-11-11,
git f3f113d) documents a cheap initial presolve sweep, aggregated implications,
dual fixing within probing, and parallel MIP search enabled by default.
https://github.com/ERGO-Code/HiGHS/releases/tag/v1.16.0
N850 spent504s in old HiGHS1.8 presolve and failed full83 recovery. These
changes justify testing a new engine; do not assume a speedup or a solution.

Model EXACTLY frozen N846 dense head/passive-partner flow, ALL variables
binary as N849, no anonymous pooling. Same immutable N848/N849 sources
848000/848001, p29/D12/rightS2/K14/common reset,261 training/87 reserved each,
no PT equality, language, numeric deck order, source hints or warm starts.
Use native highspy==1.16.0 with SciPy1.16.3 only for frozen sparse-matrix
construction. Pass the identical canonical CSC matrix, bounds, integrality,
zero objective and row order that SciPy MILP receives. Independently verify
round-trip native model coefficients before solve. New API/version bundle is
not an isolated causal presolve benchmark; all prior results stay unchanged.

Preflight: the two exhaustive-unique seven-card positives and two exhaustive
infeasible corrupted negatives from N846, unchanged. Same native API/options,
10s native per tiny case; verify source keys/known feasible flows, every returned
primal and every original clause-free integer-array replay. Check exact matrix/
bounds/integrality round trip. Stop before29 fit on any disagreement. Native
numerical infeasibility alone is not an exact certificate; tiny brute force is.

29-card search: one zero-objective call each,120s native/180s actual-interpreter
process guard, threads16/parallel='on'/presolve='on'/other defaults. Accept native
option status and read them back. Retain native log and iteration/node/phase
counters; configured threads do not establish16 active branches. Corrected
N851 direct-base bootstrap, pre-fit PID identity probe,32GiB RSS/40GiB private/
8GiB available guards from start. Full known source flow independently checked
BEFORE fitting, absent from sanitized worker request. No retries, seed/objective
or configuration sweeps. Stop after first failed recovery/prediction gate.

First physical key frozen before exact source-key and87 reserve comparison under
original source heads. Both positives must recover/predict before a separately
frozen83-card run; no83-card or actual fitting here. Data and keys exposed by
N848/N849; reuse is diagnostic, not blind replication or a statistical null.
Native timeouts/limits/infeasibility are not cipher exclusions.

Independent audit all native-roundtrip hashes, package/binary/version/option
metadata, source/control/request/code hashes, known/returned flow equations,
all-binary values, literal vs stationary-frame physics,87 reserve predictions,
actual PID/resources, native/external terminal statuses. Full1036 sole actual
corpus loaded/hash checked, not fitted or replaced with benchmark fixtures.
Positions raw zero-based/header-inclusive/half-open; benchmark87/29 split
explicit. Register outcome and baseline verification.
