# Root-integral flow recovers both thirteen-card keys in presolve

N847: both exposed N846 thirteen-card source keys are recovered exactly,
and both frozen keys predict39/39 reserved ciphertext cells. This is a
small planted-key result, not a recovered Eyes key or a demonstrated
83-card recovery method. No actual target fitting occurred.

Only169 INITIAL occupancy variables are binary. The remaining27956/28197
state/partner-flow variables are continuous. Given an integral root, the
emitted card fixes its head and the occupied partner slot fixes the passive
card, forcing the exact next state. Induction gives the physical cipher.
The key choice is still13!; this formulation does not remove that complexity.

| Exposed source | Native time | External worker time | Result |
|---|---:|---:|---|
| 846200 | 0.323s | 1.441s | Exact key,39/39 reserve |
| 846201 | 0.326s | 1.374s | Exact key,39/39 reserve |

Both HiGHS1.8.0 calls return Optimal, zero row/bound/integrality violations,
zero gap and zero branch nodes. Native logs explicitly say Presolve: Optimal;
all rows/columns are eliminated. Search does not begin because presolve
already supplies a valid key. The prior continuous LP's71.72s fractional
case stays unchanged; this is a separate integer formulation and run.

## Configuration deviation

SciPy1.16.3 forwards threads16. However parallel='on' is rejected by its
HiGHS wrapper: only True/False are accepted, so that option falls back to
the default. Logs and original code/plan are preserved. No16-core use or
parallel speedup is claimed; neither case branches. Audit status is
PASS_WITH_PARALLEL_OPTION_DEVIATION. A future larger test should use the
accepted Boolean option, with a separately frozen configuration.

Each case has one60s native call and90s process guard; no limit fires and
both child processes exit0. No retries, warm starts, source-key pins, imported
fractional solutions, PT word hypotheses, or language assumptions. Workers
receive only parameters and training ciphertext in sanitized request JSONs.

Independent audit verifies request contents, immutable model code, root-only
integrality mask, all primal occupancy/flow equations, exact physical training
replay, exact source-key equality, all78 reserve predictions, native terminal
statuses/log phases and the option fallback. Both primal vectors have exact
zero residuals under the independent flow interpreter.

Sources/keys/data were already exposed by N846; this is a diagnostic reuse,
not blind replication or an engine-ranking experiment. Different valid keys
would establish compatibility only. The full1036 actual corpus is hash-checked
but not fit; no substitute benchmark is called the analysis corpus. Raw
positions are zero-based/header-inclusive/half-open; benchmarks use explicit
39-cell training prefixes and13-cell reserve suffixes per panel.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_root_flow_mip/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_root_flow_mip/check.py
```

Input/model/worker/primal/log hashes in result.json/audit.json.
Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
