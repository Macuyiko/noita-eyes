# HiGHS1.16.0 does not pass the dense29-card recovery gate

N852: UNKNOWN/time limit, no key or prediction. Same first29-card source
that dense N849/HiGHS1.8.0 recovered in108.761s. The newer engine does not
improve this gate at the frozen120s budget. Source1,83-card and actual Eyes
fits remain UNRUN. This is not a cipher exclusion or a general solver ranking.

The upgrade was justified by specific documented presolve changes (initial
cheap sweep, implication/probing changes) and new parallel MIP support in
the official [v1.16.0 release](https://github.com/ERGO-Code/HiGHS/releases/tag/v1.16.0).
The locally installed highspy1.16.0 reports git f3f113d. No improvement was
assumed from those release notes; this experiment checks the actual instance.

## Same physical problem, checked native interface

Exact frozen N846 dense occupancy/head/passive-partner equations, ALL322654
variables binary as N849; p29/D12/rightS2/K14/common arbitrary root deck.
Immutable source848000,261 training/87 reserved, no plaintext equality,
language, root hints, warm start or imported solution. All identities remain
represented after their last read; the failed N851 pool model is not used.

Native highspy interface receives the same canonical CSC matrix, row order,
zero objective, row/column bounds and integer types that SciPy MILP receives.
Round-trip readback is identical:322654 columns,340663 rows,1394900 nonzeros.
Canonical model SHA256:
8c250b87720ee3c00482491e90cbf7a488ee6fb75d57bf1d7ddf140abae7a92c.

The native API/version bundle differs from the old SciPy/HiGHS wrapper;
this does not isolate one presolve change as a causal speed difference.
No algorithm patch or option sweep. All native options return OK and read
back as time_limit120,threads16,parallel='on',presolve='on'. Other defaults.

## Correctness preflight

The unchanged N846 two7-card positives and two corrupted negatives pass
with the same native API. Each positive has exactly one training key and
each negative none under exhaustive7! enumeration. New engine recovers
both positive keys and reports both negatives infeasible. Every feasible
primal is independently checked; tiny exact enumeration, not native numerical
status alone, establishes the negatives. All four canonical matrix readbacks
match before solving. No tiny source truth is supplied to fitting.

The independent audit re-enumerates20160 roots over those four cases,
checks both full29-card sources, immutable control bytes and sanitized
request, reconstructs the full29-card matrix and its exact readback hash,
checks source0's full known flow with zero residual before fitting, and
verifies the engine binary and accepted options. Audit PASS.

## Native run

| Quantity | Source848000 |
|---|---:|
| Build and checked native transfer | 0.985s |
| Native solve call | 124.587s |
| Internal HiGHS total | 124.42s |
| Internal presolve / solve | 124.38s /0.03s |
| External worker interval | 127.078s |
| Completed branch nodes / simplex iterations | 0 /0 |
| Returned physical key | None |

The120s limit is soft; overrun is preserved. The180s actual-process guard
is unused; child exits0 normally. No OOM/resource guard fires. No16-active-
branch claim: the new engine supports parallel MIP, but search never proceeds
far enough here to demonstrate parallel branch work.

Presolve ends with56039 rows,93113 columns,729603 nonzeros. Logs explicitly
show probing work at intermediate stages; after the limit there is no
incumbent. The API's ipm_iteration_count=-1 is an uninitialized/not-run field,
not negative work. No recovery, reserve forecast or actual compatibility
conclusion follows.

The corrected direct-base bootstrap passes its pre-fit Popen-PID versus
actual-interpreter-PID probe. Native PID56228 has127 resource samples from
the real worker handle, not uv's launcher. No late monitor attachment or
after-start known-flow audit is required. Resource/process records and
all input/key/model/code hashes are retained.

highspy binary SHA256:
ad5a6f7e01e5a3d23d297d9e9f91ebb53a911d1b005e054d08630ccd19bd0bf2.
Source key SHA256 (compact JSON):
9f974dedb94089672730e607484371405e1068d552b22bdb9612ecc451c2b52d.
Training CT SHA256 (compact JSON):
d366c796ac3dc5e0ef1cb87b49093026f029b9843ac350f3879cfaf62ba4af9f.

## Scope

All controls/keys were exposed by N848/N849. Selection, budgets and stop
rule remain fixed. Source1 unknown fit is unrun after the first failure.
The dense HiGHS1.8 result remains the demonstrated29-card method; neither
this engine upgrade nor N851 pooling warrants an83-card retry.
The next improvement needs a concrete inference/encoding change that keeps
useful identity constraints, rather than an unchanged longer native call.

All1036 sole actual corpus cells were loaded/hash checked, not fitted or
substituted with these fixtures. Raw positions zero-based/header-inclusive/
half-open; benchmark87-cell training and29-cell reserve per panel explicit.
No blind historical prediction, statistical null, key/plaintext/language
identification, or numerical infeasibility-as-proof claim.

```text
uv.exe run --no-project --with scipy==1.16.3 --with highspy==1.16.0 python -B experiments/naugam_highs116/preflight.py
uv.exe run --no-project --with scipy==1.16.3 --with highspy==1.16.0 python -B experiments/naugam_highs116/run.py
uv.exe run --no-project --with scipy==1.16.3 --with highspy==1.16.0 python -B experiments/naugam_highs116/check.py
```

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
