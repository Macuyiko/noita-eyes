# Explicit AND rows still do not recover the full83-card planted key

N854: externally limited UNKNOWN, no key, prediction or actual Eyes fit.
The600s native soft limit did not return a terminal status; the actual-process
780s guard stopped the solver. Source1 unknown fitting remains UNRUN by the
frozen failed-gate rule. No cipher/parameter exclusion follows.

Same immutable N850 source850000, p83/D33/rightS8/K41/common root,817 training
cells (708 unique prefix edges),210 reserved. All83 cards/41 heads present in
training. Both sources850000/1 and all keys/data were already exposed; they
are reused unchanged, not regenerated or selected. No PT-word equalities,
language, resync, hints, warm starts or imported solver solution.

The exact N853 dense model retains every identity and adds only redundant
local AND rows. N853's two29-card successes/174 reserved predictions remain
valid; they did not establish this larger capability. First key would have
been frozen before exact-root/head/210-reserve comparison; none exists.

| Quantity | Observed |
|---|---:|
| Binary variables | 7264597 |
| Base equalities | 5024134 |
| Base partner inequalities | 2380296 |
| Added local AND rows | 4760592 |
| Total inequalities | 7140888 |
| Model construction | 13.465s |
| External guard sampling time | about780.4s |
| Overall worker interval including teardown | 782.037s |
| Worker exit code | 1 (parent termination) |
| Returned native status/key | None /None |

SciPy1.16.3/HiGHS1.8.0, zero objective, presolve enabled,
threads16/parallel=True, otherwise frozen defaults. The log reaches
11420721 rows/6568767 columns/41579001 nonzeros at11s, then8684950/
4341192/42902945 at107s. It records no later search start or native terminal
counters before termination. The last logged phase is presolve. Final
LP/branch counts are unavailable, not reported as measured zero. No16-active-
branch or native TimeLimit claim is made; this is the external guard outcome.

The guard follows actual base-interpreter PID54300 from launch, verified by
the successful pre-fit Popen/child PID probe.781 resource samples; lifetime
sampled peak RSS25071570944 bytes (about23.35GiB), observed peak private
31340974080 (about29.19GiB), minimum system available23717621760 (about22.09GiB).
The36GiB RSS/48GiB private/8GiB available guards do not fire. No OOM. The
actual solver PID is subsequently verified absent; no launcher/orphan issue.

Full known-source dense flow and every local product were independently
checked with zero residual BEFORE unknown fitting; never delivered to the
worker. Independent audit PASS replays both immutable sources and checks
their original key/train hashes,817/210 split, all83 training labels, sanitized
request, full source0 flow/products, pre-fit timing, frozen model/preflight
proof, resource/PID/terminal records and hashes. It reuses N853's generic
row-by-row proof; it does not rebuild the full83 sparse matrix independently.
No unknown primal/key was returned to audit.

Source key SHA256 (compact JSON):
157ffec162fa10d2a2bd52f34a332b2c45a8e38384cb6e0e8d351c68b993bacd.
Training SHA256:
4a4307d877a98f7ef351d349c12d819fa3c57c70d8b789fc92842a0b22179f04.

This representation improves one small control but does not scale at the
declared full-size budget. An unchanged longer MIP run is unsupported.
NEXT_IDEA.md records a different direct Boolean slot-value circuit for
inventory/validation next; it has not been implemented or tested here.

All1036 sole actual corpus cells loaded/hash checked, not fitted or replaced.
Hypothesis first raw cell external gives1027 payload;817/210 split explicitly
uses payload prefixes. Coordinates raw0-based/header-inclusive/half-open.
No historical key, plaintext, language, blind forecast or cipher exclusion.

```text
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_and83/run.py
uv.exe run --no-project --with scipy==1.16.3 python -B experiments/naugam_and83/check.py
```

Corpus SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
