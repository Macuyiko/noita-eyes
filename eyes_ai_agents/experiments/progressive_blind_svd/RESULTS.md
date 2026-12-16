# N164: blind Fourier-SVD whole-key recovery fails the first fresh pair

**Neither SVD-initialized run recovers the planted key. No actual Eyes fit was
run.** The remaining six generated workers stay unrun under the frozen gate.
Unlike N162/N163, no phase or other key information was supplied to workers.
This is failure of this finite blind inference method, not a cipher exclusion.

| Case / initialization | Prefix errors /688 | Selected/true K | Correct q /83 | Correct beta /9 incl. anchor | Correct suffix /348 |
|---|---:|---:|---:|---:|---:|
| Original / SVD | 98 | 37/26 | 3 | 1 | 1 |
| Original / random | 105 | 37/26 | 3 | 1 | 8 |
| Relabelled / SVD | 96 | 37/26 | 1 | 1 | 5 |
| Relabelled / random | 108 | 37/26 | 4 | 2 | 4 |

Both source-truth keys have prefix cost0. Lower prefix error than random
initialization is not recovered codes, meaningful plaintext, a global optimum
or evidence that Eyes uses this mechanism. The original and relabelled instance
are equivalent, not independent negative controls/replications. There is only
one new independent source here; no population success-rate estimate follows.
N163's supplied-phase first-pair success and second-pair failure are unchanged.

## Method and checks

For each of41 Fourier modes, a9x83 occurrence matrix is factored numerically.
Its leading left/right vectors propose panel phases and an arbitrary symbol
ordering. These are heuristic approximations on finite, carrier-conditioned
samples. All41 proposals enter fitting; no mode is selected using truth or
suffix. The equal-budget random arm also has41 initial order/phase pairs.

Each arm runs all37 support sizes and32 exact whole-ordering/phase/topK-support
sweeps per initialization,48544 assignments. Prefix-only deletion of unused
support members and candidate ranking is the already-frozen N163 rule.
Together both workers complete194176 native whole-ordering assignments,
1553408 phase blocks and128932864 phase candidates. Times76.7271118 and
77.1408260seconds; workers overlapped, not a controlled timing comparison.
No600s cap or retry. Both workers finished/froze before any key/suffix evaluation.

The independent checker imports no NumPy or fitter. For every recorded SVD it
checks direct occurrence-matrix reconstruction, orthonormality, singular-value
order and phase/rank derivation. Maximum actual reconstruction residuals are
1.1511e-14 and1.0186e-14, below the frozen1e-8 tolerance. This is numerical
factorization validation, not proof of the rank-one model or identifiability.
Thirty-two reused tiny block fixtures and12 new n7 complete-period supplied-key
plants (36modes,504physical cells) pass. Those simple plants do not substitute
for full-size blind recovery.

All6068 saved last q assignments have independent dual certificates totaling
40801232 inequalities. The checker also verifies every saved last phase scan
(4029152 candidate values), histogram, canonical key and final selection; earlier
native sweeps/calls are not all independently certified. All8 new source RNG
keys/conjugacies and8288 physical-wheel cells are reconstructed. All prefixes
happen to cover83raw labels, without conditioning. Three damaged actual SVD
factor/phase-minimum/input artifacts are rejected. The source's previous-output
carrier rejection remains explicit; no iid sampling assumption is promoted to
an observation about actual Eyes.

## Post-fit length-component diagnostic

Algebraically, summing each matrix row over all raw labels yields
sum_t exp(2*pi*i*k*t/83), which depends only on panel length. Its row-constant
component contains no ciphertext-specific information. After the failed gate,
a separate scalar diagnostic verified that identity and the orthogonal energy
decomposition for all41 modes; a same-length transformed fixture agrees.
In this case the component accounts for at most1.3791% of total matrix energy
(mode1), down to0.00648% (mode34). Its existence does not establish it caused
the failure or that centering would recover keys. No centered SVD, refit or
revised selection was run. This post-evaluation observation does not repair N164.

Source SHA256:
`0206ea79d50c9733af329564889d89ed31186ffc4f26dd103130ef6ba37674cd`.
Engine SHA256:
`3427ad289f1e4d849979c06724cf06cc298ce2e0d1eeea393ff66a96937980d0`.
Pair audit0_audit.json binds source/input/true and selected key/code/helper/dual
hashes; window_diagnostic.json separately binds its post-fit inputs/code/audit.
No protocol, source, engine, worker or ranking change after evaluation.

Preparation/workers used uv Python with NumPy/SciPy; checker and window diagnostic
used stdlib-only `uv run --no-project python -X utf8 -B` and paths in this
experiment. Worker sessions15217/79416 and checker40723 completed terminal
exit0; diagnostic exit0. No live jobs/timeouts and actualfits0.

Full sole actual corpus data/corpus.json unchanged, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Positions zero-based/header-inclusive/half-open. Synthetic prefix688/suffix348;
all actual target data previously exposed. No untouched-target prediction,
historical key, language, plaintext meaning or puzzle solution established.
