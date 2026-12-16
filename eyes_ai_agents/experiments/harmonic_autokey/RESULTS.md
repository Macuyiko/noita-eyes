# N66 — harmonic global-key recovery fails at the frozen finite sample

**All eight positive recovery gates fail. No Noita key/transition/letter fit is
run, and no cipher or language is excluded.** The method recovers the exact
normalized key on all20ideal population operators, but not on any of the eight
1,036-cell synthetic positives or eight paired dependence controls.

## Distinct model-conditional recovery method

Same unresolved deterministic-increment model as N36:

```text
(q(current_raw)-q(previous_raw)) mod83 = s(plaintext_letter)
```

One arbitrary shared wheel q;26distinct nonzero increments; raw0reset per panel;
ordinary first symbols. English, the wheel and this mechanism are hypotheses,
not established Noita observations. No plaintext alignment/crib is used.

If increments are independently distributed with a stationary law, the population
transition operator is a conjugated circulant. Its simple nonconstant right
eigenvectors are Fourier characters of q. This suggests a *global* reconstruction,
not more N36/N38local entropy moves, N23temperatures, N55beam widths or N32's
symmetric co-column initialization. See `DERIVATION.md` for the identity and its
finite-sample/dependence/degeneracy limits.

For each688-cell prefix, build directed counts including reset edges. Apply the
fixed total-Laplace-mass1row normalization, compute one right eigensystem, discard
only the constant pair, and assign every remaining usable vector's phases to the
83roots using one quantized integer82x82assignment. Normalize q(0)=0,q(1)=1.
Select the exact maximum increment-profile product, ties lexicographic q, before
truth or348suffix diagnostics. Retain every candidate, including duplicates.

## Finite-sample outcomes

Eight fresh positive keys are distinct. Positives0–3use IIDEnglish-monogram
numeric letters;4–7use pinned Frankenstein passages at offsets120000/125000/
130000/135000. Each has the canonical nine panel lengths. Each paired control
shuffles plaintext separately within every panel's prefix/suffix and encrypts
under its positive's **same key**. These are synthetic dependence comparisons,
not Noita nulls, separate book sources or ciphertext-motif-preserving controls.

| Positive | Source | Selected qagreement /83 | Prefix support | Suffix membership /348 | Paired-control qagreement/support/membership |
|---|---|---:|---:|---:|---|
|0|IID|4|81|346|4 /80 /346|
|1|IID|4|76|344|2 /80 /343|
|2|IID|2|80|343|3 /82 /348|
|3|IID|2|81|345|2 /81 /347|
|4|Book|3|82|348|4 /81 /347|
|5|Book|4|77|328|3 /80 /343|
|6|Book|3|81|347|2 /81 /345|
|7|Book|2|78|341|3 /78 /340|

Every qagreement includes the two fixed affine anchors; none is meaningful full
key recovery. All selected supports exceed26. High suffix membership follows
from broad decoded support, not recovered characters or predictions by a valid
26-increment key. The exact gate requires ALL83key positions, support<=26and
at least314suffix memberships in each positive. None passes.

All16datasets have complete83-label prefix coverage and finish all82nonconstant
candidate assignments. There are **16eigensystems/1,312native assignment calls**,
16discarded constant pairs, no zero-component skips, coverage skips, timeout or
fit interruption. All16budgets are identical; every candidate is evaluated even
after a good/true one could have appeared. No restart/refinement is added.

After selection freezes, the true keys have23–24observed prefix increments and
strictly larger profile scores than the selected keys in all16datasets. Truth
is diagnostic only, not another selected candidate or a rescue initialization.
These results do not prove global optimality of truth, an information-theoretic
sample barrier, or impossibility for other reconstruction methods. Because the
IIDpositives also fail, English temporal dependence alone cannot explain away
this method's failed calibration.

## Exact algebra, assignment and source gates

- All16small n5/7and4n83population operators recover exact normalized q. Every
  Fourier frequency satisfies the direct-coordinate operator identity. These
  information-rich operators have equal row totals and simple modes; they are
  not sampled Noita-sized source streams, meaningful plaintext or Noita evidence.
- Their408nonconstant assignments plus32phase-cost fixtures pass exact integer
  optimality checks; the32fixtures additionally exhaust all assignment permutations.
- Sixteenn5profile/gauge fixtures exhaust1,920qpermutations. Literal raw-edge
  histograms and exact profile products agree, including affine-gauge invariance.
  Suffix changes leave the prefix count input unchanged.
- Eight negatives reject a wrong eigenpair, invalid/nonoptimal assignment, wrong
  phase cost/profile score/gauge, budget overrun and suffix leakage.
- Source bytes and normalization are pinned to the N43/N53Frankenstein resource:
  332,392ASCIIletters. Its text was previously exposed, with domain-separated
  new keys, not a new author/holdout or hypothesized Noita source.
- Every full synthetic cell physically replays, all16,576cells across16datasets;
  paired controls preserve the named plaintext/split histograms and no-double
  mechanics. No key/coverage/passsage replacement or post-outcome gate change.

The finite fits' timed producer/literal-check/artifact loops total8.815410seconds,
not isolated native kernel timings. Sixteen gzip artifacts total1,939,295bytes.

## Independent audits and preserved dependency failure

The independent checker imports no fitter or input producer. It reconstructs
transition counts from original coordinates; checks every returned right
eigenpair's literal complex residual and spectral trace checks; rebuilds every
quantized matrix; proves every assignment optimal by exact integer primal/dual
equality and feasibility; regenerates all candidate keys/scores/selection,
sources/keys/shuffles, full physical replays and frozen suffix/gate outcomes.
Its compressed transcript retains1,720ideal/full assignment dual certificates;
the32small additional assignment cases have exhaustive optima in preflight.

The extra runtime/input guard checks all four recorded NumPy/SciPymodule files
(including the eigensystem/assignment extension binaries), library versions,
all entry summaries, exact prefix/count-matrix hashes and zero target fits.
It was added without modifying frozen producer/checker files. It supplements
the semantic audit; it is not a complete environment/BLAS-library inventory or
formal proof that no possible side channel exists.

Both audits pass. Numerical completeness of the library's returned eigensystem
relies additionally on the bound source/library execution, not merely residuals;
the checker does not prove a global optimum over all83!qor historical meaning.
This is separate same-agent code, not independent human review.

An initial plain-uvimport check exited1because NumPy was absent, before any fit
or preflight. `ENVIRONMENT.md`preserves it. Explicit isolated dependencies
NumPy2.5.4/SciPy1.18.1resolve that environment issue; no model/search/gate repair.
SciPyassignments use native code and are explicitly counted. There are no native
SAT/CPcipher solver calls, language fits, external acquisitions or target fits.

Bindings:

- Preflight: `11a661474281ecd2d2d65802963e583c9d1e0192eb220189bba896911106d855`.
- Original result: `b6e4975053048b33793e22802d3338875bd95cb5e73e1ee4991c444eef987ccc`.
- Eigenpair/dual/source audit: `aa29172ad3d43b0cf6314f5f6cabc4be7273733d31312381bdcc3e85c017e3e3`.
- Runtime/input guard: `9f7d0a1ba66ff7a58f95c5f638111f3c935e815903e1329a33bb8c916a06027f`.

Exact code/resource/normalized-source/keys/plain/raw/artifact/binary hashes are
retained. Original producer status remains audit-pending; separate audit artifacts
supply completion evidence. Writers refuse overwrite; no commits or pushes.

```text
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/harmonic_autokey/run.py --preflight
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/harmonic_autokey/run.py
uv run --no-project --with numpy==2.5.4 --with scipy==1.18.1 python -B experiments/harmonic_autokey/check.py
uv run --no-project python -B experiments/harmonic_autokey/runtime_audit.py
uv run --no-project python -B verify.py
```

The sole canonical analysis corpus remains the full1,036cells, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, loaded for
shape/integrity only. **Zero target transition cells** enter inference. Original
positions are zero-based/header-inclusive/half-open;688/348synthetic splits are
frozen. All historical Noita data are exposed, not an untouched held-out target.

After the reviewed ledger-only manifest update, baseline verification passes
14tests,24hash-pinned files and80scoped ledger entries. This is not decryption.

## Complete solving-objective audit

Actual historical mechanism/key: **not recovered**. Meaningful all-nine plaintext:
**not established**. Independently distinguishing solution validation: **not
achieved**. N66calibrates and rejects this finite-sample recovery method, not the
cipher family or the full solving objective. Earlier failures/UNKNOWNs remain
unchanged. The full goal stays active, with no overall research blocker.
