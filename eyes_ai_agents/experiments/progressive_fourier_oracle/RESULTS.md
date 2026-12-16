# N162: supplied-phase Fourier candidates contain the true order; gate fails

**The frozen exact q+S gate fails on both first-pair workers. No actual Eyes
fit was run.** Fourier initialization nevertheless generated the exact hidden
ordering in both candidate pools, given the true panel offsets. The frozen
prefix selection chose that ordering only in the original case. Supplied
offsets are oracle information; none of this is blind full-key recovery.

| Case / initialization | Prefix violations | Selected/true K | Correct q /83 | Correct suffix codes /348 |
|---|---:|---:|---:|---:|
| Original / Fourier | 0 | 27/26 | 83 | 348 |
| Original / random | 0 | 33/26 | 1 | 2 |
| Relabelled / Fourier | 0 | 31/26 | 1 | 5 |
| Relabelled / random | 0 | 34/26 | 1 | 5 |

The original selected Fourier key has the true q but includes one unobserved
support value0 in addition to all26 true support values. It passes code
prediction but fails the preregistered exact-support gate. That gate is not
changed afterward. The relabelled selected Fourier key is a different compatible
prefix fit with poor frozen suffix predictions. Thus zero prefix violations,
even with supplied phases, do not establish the right ordering.

## Post-fit candidate-pool diagnostic

After the frozen selections were evaluated, each saved profile was compared
with its planted q. Fourier produced the true q once at declaredK27 in the
original pool and twice at declaredK33/35 in the relabelled pool. Neither random
pool contains the true q. This uses known truth for diagnosis, not selection,
and is not a second valid recovery gate. The unused support entries inflate the
declared sizes attached to these correct-order candidates. A future candidate
canonicalization/selection rule must be frozen and tested on fresh sources;
this result cannot be relabelled a strict gate success.

This is one source and an equivalent relabelling, not independent statistical
replications. Arbitrary label/gauge and assignment tie choices can change the
heuristic path even when the cipher instances are equivalent. Both arms had the
same41initializations perK, all37sizes and32sweeps:48544assignments perarm,
97088 perworker,194176 total. Times41.5543767/43.1213551seconds for complete
workers; no600s cap. All six later workers remain unrun.

## Method and independent audit

At supplied beta, raw-label occurrence times yield41Fourier phase rankings,
normalized to q(0)=0. Every mode is retained. Quantized phase ties and zero
features follow the frozen numerical rule. The random arm has41 prefix-independent
random orders. Both perform exact whole-q assignment and topKsupport updates;
the frozen final selection uses prefix(errors,K,q,beta,S), never suffix scores.

The independent stdlib checker rebuilds occurrence features directly, checks
phase bins/orders, random starts, all6068 saved profile winners/last assignment
duals and support histograms/selection. The duals certify40801232 inequalities;
earlier sweeps and every native call are not independently dual-certified.
Thirty-two tiny assignment fixtures and16 complete-period supplied-key plants
(48modes,672physical cells) pass. Those designed plants are mechanics checks,
not typical83-size recovery. All8 fresh sources/RNG keys and8288 physical-wheel
cells are independently regenerated; all prefixes happen to cover83raw labels,
without resampling. Three altered actual key/cost/input artifacts are rejected.
The checker was extended additively to record unused support and truth-q pool
matches, then rerun; source/engine/inputs/selection/gate were unchanged.

There was an evaluation-sequencing deviation: after the original worker finished,
its q/support were compared with truth while the already-running relabelled
worker was unfinished. The protocol requested both workers finish before those
comparisons. Both worker inputs and engine were already frozen, and the second
worker continued its full identical budget without modification, but the
receipt is not claimed to follow the prescribed joint unblinding order. The
worker itself never reads q/S/truth/suffix; beta is intentionally supplied.

Original worker session78801 and relabelled3378 completed terminal exit0.
Initial checker session27743 completed exit0; the additive audit was rerun.
No live fits, timeouts, post-generation source/engine changes or actual fits.
Preparation/fit used uv Python with NumPy/SciPy; checker stdlib only, all with
`--no-project python -X utf8 -B` and experiment-relative script paths.

Source SHA256:
`295f62fe100c7d98a146f5e6fdff2de2eec3b33ae054ffe8e7f999e1a487c716`.
Engine SHA256:
`5d31e399c531828741d96719edab278e6c28cefc109dff0e4609653a1af03ac6`.
Full source/input/true-key/selected-key/code/helper hashes in sources.json,
worker receipts and audit.json. Full1036-symbol data/corpus.json unchanged,
SHA256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates zero-based/header-inclusive/half-open. Synthetic prefix688/suffix348;
all actual target data previously exposed. No historical key, plaintext language,
meaning, cipher-family exclusion, untouched-target prediction or solution.
