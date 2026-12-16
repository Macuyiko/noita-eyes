# Explicit binary flow recovers both29-card keys and all174 reserved cells

N849: both frozen N84829-card controls are recovered exactly without key
hints, and each key predicts87/87 reserved ciphertext cells. This passes
the29-card recovery gate. It is not an83-card recovery, actual Eyes fit,
historical cipher identification, plaintext or language result.

The substantive change from N848 is to declare ALL occupancy and passive
partner-flow variables binary, instead of only841 root cells. Later values
are mathematically integral already, given an integral root, so this does
not change which physical keys are possible. It exposes that structure
to presolve. The322654 binaries are not independent choices; the initial
29! deck determines all later values.

| Frozen exposed source | Native time | External time | Result |
|---|---:|---:|---|
| 848000 | 108.761s | 110.328s | Exact key,87/87 reserve |
| 848001 | 38.580s | 40.079s | Exact key,87/87 reserve |

Both are solved completely in presolve: zero branch nodes, zero LP
iterations, zero gap, and exact zero bound/integrality/row residuals.
The first model has322654 binaries,238351 equalities and102312 inequalities.
Its final presolve stages at82/101/105/108s reduce to zero columns and then
zero rows. This is a successful presolve result; no parallel branch search
or16-core speedup is claimed.

N848's same first-source/root-only-integral model exhausted120s in the
root relaxation with no key. That failed run remains unchanged. Both
versions use the same frozen data, equations, solver and caps. The exact
worker-text comparison verifies that only the integrality mask and its
binary-count metadata change. This instance demonstrates a useful encoding
improvement, not a general dimension-independent speedup guarantee.
Source1 was never attempted by N848, so there is no paired root-only time
for it.

Parameters p29/D12/rightS2/K14, common arbitrary initial deck, no plaintext
equality, language, resync condition, warm start or source-key pins. Both
sources use three116-cell input panels; fit87 per panel (261 cells),
freeze the first physical key, then predict the87 reserved cells under
the original source input heads. Sources/keys were exposed by N848, so
this is diagnostic reuse, not blind historical prediction or a new
independent source draw.

SciPy1.16.3/bundled HiGHS1.8.0, zero objective, presolve enabled, threads16,
accepted parallel=True,120s native/180s process guard per case. Both exit0
normally, no cap or guard fires, no restarts or option sweeps. Option
forwarding warnings are retained; the old string fallback is absent.

Independent audit PASS:

- Frozen control bytes identical to N848; every source key/input/CT
  independently regenerated with the stationary-board rotation clock.
- Sanitized worker requests carry only parameters and training ciphertext.
- All-variable integrality masks, immutable model equations and exact
  worker-text changes checked.
- Both known-source AND both returned full primal vectors satisfy every
  independently reconstructed occupancy/flow equation with zero residual.
- Every returned value is integral, both integer-board training replays
  succeed, both keys equal source truth, all174 reserve cells match.
- Native status, terminal process state, hashes and accepted option type
  checked. Neither native Optimal nor a checksum substitutes for replay.

All1036 actual corpus cells are loaded/hash checked but not fitted.
Benchmarks never replace data/corpus.json as the analysis corpus. Raw
coordinates zero-based/header-inclusive/half-open; benchmark87/29 train/
reserve split is explicit. No statistical null, p-value or cipher exclusion.

This clears one meaningful scaling gate and justifies investigating a
larger planted recovery instance. It does not yet justify claiming an
83-card capability. The large binary flow representation and presolve
cost remain material scaling risks; an actual target attempt still needs
a full-size recovery gate.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_binary_flow29/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_binary_flow29/check.py
```

Sources, requests, exact model/worker/input/log/primal hashes and native
counters are in result.json/audit.json. Sole actual corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
