# Affine common-base / one-top-swap family excluded in its stated scope

**No historical mechanism, plaintext or language is recovered.**

The exact mechanical recovery gates pass: all eight full-length plants recover
their true affine base using ciphertext prefixes only, then predict ALL 348
suffix cards from the frozen base and supplied synthetic input-selector suffix.
Total known-input synthetic forecasts: 2,784/2,784 exact. This does NOT imply
that Noita plaintext/input selectors are known. All eight optional language
recoveries pass too (98.3–100% suffix character accuracy).

The 32 tiny cases exactly match independent actual-deck enumeration of all
20 p=5 bases: 16 have survivors, 16 are excluded. Synthetic forward/inverse,
no-repeat and frozen-known-input forecast unit checks also pass.

For the full canonical Noita corpus, none of the 6,806 candidate affine bases
has <=42 distinct decoded selector values on training. Every base reaches its
43rd distinct selector and is rejected. Thus this exact capped family is
incompatible already on the fixed prefixes; no real language fit or frozen
suffix prediction is available. All eight global-label-permutation controls
also fail, so there is no distinctive positive mechanism signal.

The complete 1,036-cell corpus was loaded and validated. Training is the same
688 header-inclusive prefix cells; evaluation would be the remaining 348.
All cells were previously inspected. No plaintext-alignment equalities are
assumed, and no old workspace code is an executable dependency.

The independent checker imports no modular-position search code. It enumerates
every base with actual card lists and precomputed forward permutations, checks
all rejection-transcript hashes and coordinates, regenerates every plant/key,
verifies frozen known-input forecasts, and uses independent scalar language
scoring for all optional planted plaintext fits. It confirms all 6,806 rejects
for the target and each control.

```text
uv run --no-project --with numba python -B experiments/affine_top_swap/test_mechanics.py
uv run --no-project --with numba python -B experiments/affine_top_swap/run.py
uv run --no-project --with numba python -B experiments/affine_top_swap/check.py
```

SHA-256:

- results/affine_top_swap.json:
  `b9eda0f78243177d2908556af7a4fb345eb92904de781d88d10af19b3714427b`
- results/affine_top_swap_audit.json:
  `5e77219856c1f900c37c960edd609d98a917511e44b58c142b465bb9b8b74950`

Exact exclusion scope: identity initial deck shared by reset panels, one affine
full-deck base pi[i]=a*i+b mod83, base-before-one-top-swap timing, and <=42
distinct input selectors including first symbols. It does NOT exclude arbitrary
initial decks, non-affine bases, multiple swaps, larger selector alphabets or
the general deck family. This physical-key family is different from N04's
common-affine relabeling action. No post-hoc family expansion is counted as
success; the overall puzzle remains unsolved.
