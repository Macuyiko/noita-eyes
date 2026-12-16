# N69 — frozen wrong grids contradict the shared clock; supplied truths survive

**All 192 saved N68 wrong grids are exactly rejected on their 688-cell prefixes.
All eight supplied true plaintexts are compatible on both prefix and full
extension. This is supplied-text synthetic calibration, not a Noita solution or
blind plaintext recovery.** N68's failed recovery gates remain failed.

## Model-conditional finding

The preregistered model is `q(raw_m[t]) + K[t] = s(letter_m[t]) mod 83`, with
bijective q, 26 injective slots in `[0:30)`, arbitrary synchronous shared K,
ordinary first symbols, and the fixed N68 candidates. Eliminate K using the
first present panel in each column; normalize `q(0)=0`, `q(1)=1`, and the
smallest observed letter's slot to zero. The normalized letter slots need not
be contiguous: physical cap compatibility is checked over all 82 nonzero scales
and 83 offsets, not assumed after normalization.

Exactly 200 prefix systems and eight full extensions ran (208 of the maximum
400 allowed). All 192 wrong candidates yield literal `0=1` certificates over
GF83, at producer rows 59–235 (one-based counts, including gauges). Certificates
have 13–59 nonzero source terms. These contradictions hold even without imposing
the slot cap or non-gauge injectivity, so no nonlinear solver is needed for
these fixed texts. No candidate was changed, reselected, or refitted.

Eight truths use the same raw streams as their 24 wrong candidates each, with
the same elimination/classification budget and early-stop rules. Datasets 0–3
are N68's positives; 4–7 are its same-key plaintext-shuffled controls. These are
not independent Noita nulls, and repeated retained states are not independent
replications. Case order is eight truths, then dataset 0–7, restart 0–7,
initial/best/final; hashes bind the full frozen inputs.

## Identifiability and conditional suffix checks

Each prefix contains 688 supplied raw/plain cells; extension contains all 1,036.
Ranks below are the normalized 109-variable q/s systems. Forced q/s counts refer
to this **linear** space, before any bijection or cap inference. Unobserved unit
coordinates can receive marked fillers for a compatibility witness, but remain
unknown for prediction. Gauge counts are physical scale/offset pairs, not
historical-key identifications.

| Dataset | Prefix rank | Forced q/s | Full rank | Forced q/s | Physical gauges prefix/full | Correct known suffix | Unknown suffix |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | 109 | 83/26 | 109 | 83/26 | 2/2 | 131 | 217 |
| 1 | 108 | 82/26 | 109 | 83/26 | 2/2 | 130 | 218 |
| 2 | 107 | 83/24 | 107 | 83/24 | 4/4 | 131 | 217 |
| 3 | 105 | 83/22 | 106 | 83/23 | 4/4 | 130 | 218 |
| 4 | 109 | 83/26 | 109 | 83/26 | 2/2 | 131 | 217 |
| 5 | 109 | 83/26 | 109 | 83/26 | 2/2 | 131 | 217 |
| 6 | 107 | 83/24 | 107 | 83/24 | 4/4 | 131 | 217 |
| 7 | 105 | 83/22 | 106 | 83/23 | 4/4 | 129 | 219 |

All 1,044 known predictions are correct against the supplied truths; 1,740 of
2,784 suffix cells remain UNKNOWN. Of those, 1,736 have no trained phase
(217 per dataset), one has unforced q, and three do not match a trained forced
letter slot. Dataset 1's prefix q label 70 is an unidentified filler, not a
predicted key coordinate, even though permutation completion could constrain it.
Datasets 2/6 have slot fillers 16/25 in both systems; datasets 3/7 have prefix
fillers 9/16/23/25 and full fillers 9/23/25. All full q coordinates are forced
and match their supplied normalized truth, including dataset 1's extension.

Every supplied physical key replays its raw/plain cells, lies in the normalized
affine space, and admits its known physical scale/offset. Retained witnesses
prove compatibility only. Free letter fillers and 2–4 physical gauges remain;
there is no claim of unique physical-key recovery. The 217 untrained phases
cannot be decoded by arbitrary witness fills.

These predictions freeze the prefix space before suffix diagnostics, but all
N68 texts were already exposed and the prefix plaintext itself was supplied.
They are retrospective conditional predictions, not an untouched test or a
plaintext discovery. Rejected wrong prefixes receive `NO_PREFIX_MODEL` for every
suffix cell and no full extension; no false suffix-accuracy claim is made.

## Recovery checks and independent audit

- 128 exhaustive GF5 linear fixtures: 108 affine spaces, 20 contradictions.
  Every `5^variables` assignment is checked; generated affine spaces equal the
  full solution sets, including their complete nullspaces and forced masks.
- 64 exhaustive n5 clock fixtures: 32 oracle-compatible, 32 impossible, checking
  all 120 permutations and injective legal slot assignments. Producer outcomes:
  15 linear contradictions, 17 forced-q collisions, 30 UNKNOWNs, two compatible
  fixed cores. All 30 UNKNOWNs are compatible in these fixtures; they are not
  exclusions. Every oracle key stays admitted. These small fixtures do not
  independently cover every large-alphabet cap or s-collision branch.
- 16 raw-label renamings transport fixture 0's supplied normalized key through
  source equations and gauges. These are known-key invariance checks, not 16
  additional recovered fits.
- Nine real audit-mutation checks reject bad certificate coefficients/source,
  affine gauge, q collision, s collision, cap, phase, filler-as-prediction and
  UNKNOWN-as-exclusion. Initial unexecuted assertion-only negatives were replaced
  before preflight; no post-evaluation model change occurred.
- Standalone `check.py` imports no producer. It reconstructs literal q/s/K cell
  equations, eliminates with reverse pivots, expands every projected contradiction
  into original cell/gauge rows, checks affine completeness and projected/full
  rank difference, all gauges/witnesses/filler boundaries, physical supplied keys,
  every suffix diagnostic, 200-case coverage and source/code hashes. This is a
  separate implementation by the same agent, not independent human validation
  or authentication of a historical construction.

The 200 gzip artifacts total 478,280 bytes. Producer plus inline full-cell checks
took 3.820929 seconds, not counting preflight or the separate final audit. There
were no timeouts, unknown target solves, native solver calls, HTTP requests,
new language fits, or actual Noita equations. The canonical full corpus was
loaded for hash and length integrity only, never replaced by a fixture.

## Commands, artifacts and hashes

Successful commands, from the repository root:

```text
uv run --no-project python -B experiments/clock_linear_coupling/run.py --preflight
uv run --no-project python -B experiments/clock_linear_coupling/run.py
uv run --no-project python -B experiments/clock_linear_coupling/check.py
uv run --no-project python -B experiments/clock_linear_coupling/summarize.py
```

Writers refuse to overwrite finished results. The runner checkpoints its own
in-progress index. `summarize.py` is a post-run read-only reporter, not fit code.
A preceding stdin-piped diagnostic failed with exit 1 in the local
`uv-wrapper.ps1` argument binding (`name` invalid); the file-based reporter
explicitly resolved that invocation failure without changing any experiment.
No preflight, fit or audit failure occurred.

| File | SHA-256 |
|---|---|
| `data/corpus.json` | `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276` |
| `results/column_language.json` | `e2022b27a2643312c03e9784085cb5d480cca08583a80335bc94369e89f1671b` |
| `results/column_language_audit.json` | `2e7090d6d0ddac1b9f6ac59bd1bd3c13c4c7ae79ffa6ee0c62832f3befed7b4c` |
| `PROTOCOL.md` | `932332e57939d545f574b1c017c93a78bc0f637cd2463e4d262715854aabb5b0` |
| `engine.py` | `40d731ea03ffc53f30e8e5985f086e5c19be008fd2fff1af0f195da43a75a62c` |
| `inputs.py` | `8e0d96f1c49ffee245c4b1b5f642bdb63bd5df50750853b47df3e8b2b4474e5b` |
| `check.py` | `fad70c8a650a0cbcbbc011bcc24f91645784a45f83d73571a1ab761dc88574b6` |
| `run.py` | `99cf9fd5319bac6dd9de7d9ca58e7173e45f1f2068989f0aa358dfec0a898089` |
| `summarize.py` | `edf70dd3a67ff90440fa1f9b04c8991821e453e4eedf8aea39f02ea0fa16dc0e` |
| `results/clock_linear_coupling_preflight.json` | `97af595c70d28bc06ac20c67fdc67329bc2bc13c462690b55a52715dd8455f3d` |
| `results/clock_linear_coupling.json` | `677bbf305cd3615fa488100a77611065b13e5cbac64e2c1f3d4ccd5e651de575` |
| `results/clock_linear_coupling_audit.json` | `4d2eec4a423e488102e92e06de90a820baac84bb4a76d63f3da907930aa55acf` |

Code paths in the table are relative to `experiments/clock_linear_coupling/`.
Result/preflight indexes pin all 24 N68 fixture/fit/worker-input files and all
200 result artifacts. Each case stores exact raw/hypothesis hashes and a
supplied-key hash when present; witnesses and affine spaces are bound by the
artifact hash. Positions are zero-based, header-inclusive, half-open intervals.

## What follows, and what does not

**Deduction under the frozen model:** N68's entire retained wrong list is outside
the shared-clock family for those fixed plaintexts, not merely low-scoring under
a language model. Whole-column equality alone lost a jointly identifying
constraint. Correct supplied text identifies normalized q well on these eight
synthetics, but supplying it is precisely the unresolved recovery problem.

**Hypothesis for future separately registered work:** propagate some exact
global coupling while plaintext is unknown, rather than optimize N68's score
harder. N69 authorizes no such new search and proves no recovery capability for
it. A calibration that supplies truth cannot substitute for blind recovery.

No English, homophonic model, arbitrary shared-clock family, or Noita mechanism
is excluded. No Noita key/plaintext or independent meaning is recovered. N31
remains invalid, N42/N43 remain gated, and the previous scoped failures/UNKNOWNs
are not revised. The full mechanism/key, meaningful all-nine plaintext and
independently distinguishing validation remain unfinished.
