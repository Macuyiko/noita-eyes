# Root-directed mixed portfolio pilot: UNKNOWN, intended16-root portfolio not met

N836 tests a different branching policy on the unchanged full N835 source835000
model. **UNKNOWN**, no key. Source1 and actual fitting remain UNRUN. It does not
exclude the cipher or establish that a pure16-root-task strategy was tested.

All1027 payload cells and the two conditional E1/W1 pureR4 resets are retained:
p83/D33/rightS8/K41/common reset/raw first external/no other PT equalities.
The core model text hash before adding search_strategy is preserved and checked
against a rebuilt N835 model. No cipher constraints, model parameters, selected
data or key hints change. A decision strategy prioritizes all83 initial-card
positions using minimum current domain, minimum value, frequency-descending/card
ID tie order. Sixteen named configurations request randomized fixed search with
top-four variable selection and seeds0..15. Default fallback variable completion
is retained. These are search choices, not known key values.

Official [OR-Tools9.15 parameter definitions](https://github.com/google/or-tools/blob/v9.15/ortools/sat/sat_parameters.proto)
document named subsolver overrides, fixed search and fixed-search randomization.
They also document that shared_tree_num_workers defaults to-1, which selects a
worker count heuristically. That untouched default matters here.

## Native scheduling deviation

Search starts at6.16s with16workers. The log lists22 full-problem task types:
root00..root15 and six shared-tree tasks. Final native counters show:

- root00..root09 have positive branches/conflicts and actually search.
- root10..root15 have zero work; they were configured/listed but unscheduled.
- Six shared-tree task rows have positive search work.

Thus this is **10 root-directed plus6 shared-tree active tasks on16workers**.
An intermediate commentary incorrectly equated the listing with launch; final
counters corrected it. The intended all16-root-task requirement is NOT MET.
No post-evaluation configuration change or second unknown search was made.
The result does not settle the pure16-root portfolio question.

The separate root-pinned copy returns a physical SAT key and reproduces1027
cells/full83-card reset states. It supplies no key/clauses to the unknown job.
Unknown source0 returns UNKNOWN at63.612 native wall seconds,66.261 externally,
with60s native soft timeout/120s external guard. Clean exit0, no guard, no hard
60-second claim. Actual native response counters44973conflicts/949331branches
match the root06 row; they are not aggregate all-worker counts. No independent
peak memory measurement or explicit memory cap is claimed.

Controls and N835 outcomes were exposed before strategy selection. The pilot
uses less time than N835; it is not a controlled causal solver ranking. Its
exact-key/input recovery gate fails because no model is returned. No forecasts,
actual fit, key/language/plaintext or mechanism identification follow.

## Checks and setup failures

The integrity/physics audit reports PASS_WITH_PORTFOLIO_DEVIATION, preserving
the unmet scheduling requirement. It verifies unchanged core model hashes,
all83 initial-card strategy IDs, input hashes, fixed-search parameter counts,
all sixteen task statistics rows (including six zeros), native statuses/guards,
and independent inverse-position replay of1027 pinned solution cells.
It does not prove individual decision traces consisted only of root decisions;
default fallback completion was explicitly allowed.

Two pre-native setup failures are retained: an exact text comparison included
one trailing newline, then ORTools' nested .add() binding could not return a
held parameter object. Fixes strip trailing whitespace for the comparison and
construct a parameter object before appending it. Neither attempted a native
unknown-key solve or changed constraints. setup_initial.py/log/result and
setup_parameters.py/log preserve them. The initial audit expected all sixteen
root rows positive and failed; check_initial.py is retained, and the final audit
explicitly records actual scheduling rather than calling that expectation met.

The sole actual corpus remains all1036 cells, SHA256:
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Coordinates raw zero-based/header-inclusive/half-open, external index=raw-1.
Exact source/key/code hashes are retained in N835 sources.json and this result/
audit JSON. All structure was exposed; no blind holdout or p-value is claimed.

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_root_portfolio/run.py
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/naugam_root_portfolio/check.py
```
