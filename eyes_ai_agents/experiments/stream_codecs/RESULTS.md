# Three fixed streaming layers: calibrated recovery, no plaintext lead

**No coherent plaintext or historical mechanism is recovered. These heuristic
attempts do not exclude any broader cipher or language family.**

All twelve preregistered combinations (three codecs, four language conventions)
pass their two planted recovery gates. The 24 fresh synthetic examples recover
98.7–100% of training characters and 97.4–100% of frozen suffix characters.
The scalar audit independently regenerates every code stream, carrier, key,
accuracy and score. Each complete fit uses exactly eight 250,000-proposal
restarts, i.e. two million proposals total.

The full 1,036-cell canonical corpus is loaded and transformed reversibly;
the split remains 688 training / 348 suffix cells, header-inclusive. None of
the twelve real frozen candidates has coherent full-panel meaning or beats all
eight matched controls in its own fixed combination. Higher scores are better:

| Combination | Real suffix / char | Control suffix range / char | Real rank among nine |
|---|---:|---:|---:|
| delta83:en_space | -4.959 | -5.177 to -4.862 | 3/9 |
| delta83:en_letters | -3.967 | -4.133 to -3.879 | 4/9 |
| delta83:fi_space | -4.578 | -4.579 to -4.210 | 8/9 |
| delta83:fi_letters | -3.707 | -3.901 to -3.474 | 3/9 |
| move_front:en_space | -5.301 | -5.201 to -4.864 | 9/9 |
| move_front:en_letters | -4.106 | -4.345 to -3.951 | 5/9 |
| move_front:fi_space | -4.422 | -4.548 to -4.285 | 5/9 |
| move_front:fi_letters | -3.655 | -3.980 to -3.622 | 2/9 |
| move_back:en_space | -5.044 | -5.276 to -4.617 | 6/9 |
| move_back:en_letters | -4.005 | -4.142 to -3.825 | 5/9 |
| move_back:fi_space | -4.555 | -4.549 to -4.142 | 9/9 |
| move_back:fi_letters | -3.662 | -3.950 to -3.571 | 3/9 |

These ranks are descriptive WITHIN each combination, not p-values and not a
comparison that establishes one language. The same raw renaming controls and
the complete feature/language selection budget were used throughout. Isolated
word-like fragments, including ordinary words/names in the language resources,
do not identify plaintext or a source text.

The independent checker uses card-to-position updates, not the fitter's deck
list operations, verifies exact forward/inverse codec replay on every target
and control, and uses the previously independent Counter-based scalar language
scorer. Every key, score component, training-only restart selection, objective
sanity check, synthetic accuracy and admission flag is checked. Invariance
reported for arbitrary code-label renaming concerns the DERIVED homophonic
mapping, not invariance of numeric raw-ciphertext state layers.

```text
uv run --no-project --with numba python -B experiments/stream_codecs/test_codecs.py
uv run --no-project --with numba python -B experiments/stream_codecs/run.py
uv run --no-project --with numba python -B experiments/stream_codecs/check.py
```

SHA-256:

- results/stream_codecs.json:
  `1bfa71bd42c03a98bb340625bd50fe2828ac92e58460853fa0226ef03de1a2e5`
- results/stream_codecs_audit.json:
  `678fc8e4e8180d6a8b40a755374324e1be73c0dc50ed78bcb273c53a36af2f33`

Scope: the exact delta83/reset-zero or endpoint-rank/reset-numeric-deck laws,
four alphabets/resources and the fixed heuristic budget. An arbitrary keyed
initial ordering was NOT tested. It would be a separately priced/modelled
experiment, not an excuse to rename this negative result a success. No proposed
plaintext equality, old merged codebook, or operation-row letter claim was used.
