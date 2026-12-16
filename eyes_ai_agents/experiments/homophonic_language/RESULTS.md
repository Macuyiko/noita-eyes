# Direct static homophony: calibrated search, no plaintext lead

**No plaintext, key, language or historical mechanism is recovered. This
heuristic result is not an exclusion of static homophony or either language.**

All four preregistered modes pass the constant-output/unigram sanity checks.
All eight full-length planted homophonic examples pass recovery: training
accuracy is 99.1–100%, frozen suffix accuracy 98.0–100%. Every fit uses exactly
eight 250,000-proposal restarts, selected by training score only. The complete
1,036-cell canonical corpus is loaded; its retrospective split is 688 training
and 348 suffix cells, header-inclusive, without cross-split n-grams.

The frozen real candidates contain locally word-like fragments, but no coherent
complete message. Suffix language scores degrade greatly relative to training.
The real result does not rank first among its eight repeated-context-preserving
per-panel-renaming controls in any mode:

| Mode | Training score / char | Frozen suffix / char | Control suffix range / char |
|---|---:|---:|---:|
| English, spaces | -2.947 | -5.259 | -5.199 to -4.529 |
| English, letters | -2.506 | -4.054 | -4.272 to -3.911 |
| Finnish, spaces | -2.706 | -4.613 | -4.678 to -4.048 |
| Finnish, letters | -2.389 | -3.661 | -3.974 to -3.631 |

For comparison, planted-example suffix scores range from -1.472 to -1.878
per character. These comparisons are descriptive, not p-values; controls do
not preserve every nonopening cross-panel literal match. The key/score budget
and model selection are identical for real data and controls. All frozen texts
and mappings, including incoherent outputs, are retained in the result file.

The independent checker imports no fitter or dense-score implementation. It
re-normalizes the raw language resources, counts n-grams with scalar Counters,
recomputes the interpolated conditional probabilities and KL term, regenerates
all planted inputs and mappings, verifies each accuracy and frozen decoding,
and checks every real/control score, budget and training-only selection. It
also verifies exact global-renaming invariance of each decipherment mapping.
Synthetic mutation-delta tests agree with full score recomputation in all four
modes. The language texts are generic resources, not hypothesized Noita sources.

Commands:

```text
uv run --no-project --with numba python -B experiments/homophonic_language/prepare.py
uv run --no-project --with numba python -B experiments/homophonic_language/test_scores.py
uv run --no-project --with numba python -B experiments/homophonic_language/run.py
uv run --no-project --with numba python -B experiments/homophonic_language/check.py
```

SHA-256:

- results/homophonic_language.json:
  `da8b7f547d016fd18f3073bf2a4975c78522a33ce0bcd20754d3b748caf2ab32`
- results/homophonic_language_audit.json:
  `2916ee95a5bb85a568f91fe42b407139db6884dba14109c7d5d693c9670fdd36`

Scope: a single fixed map from raw glyph labels to the specified character
alphabets with the frozen Markov/KL objective and heuristic budget. Failure
could reflect another cipher, language, convention, resource mismatch or
optimization failure. It is not rewritten as a language/cipher exclusion.
An eventual static mapping would still need an evidenced carrier mechanism;
free observed carrier choices cannot establish historical authorship.
