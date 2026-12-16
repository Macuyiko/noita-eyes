# Result: no short-word affine contradiction found (UNKNOWN)

**Unsolved. This is neither an affine fit nor an affine exclusion.**

Commands:

```text
uv run --no-project python -B experiments/affine_compositions/run.py
uv run --no-project python -B experiments/affine_compositions/check.py
```

Both training and full-window searches enumerate all 937 preregistered freely
reduced words through length four. On the real three-window relations, no pair
of observed word paths agrees on two distinct inputs and disagrees on a third.
There are 354 distinct observed partial word maps in training and 737 in the
full-window diagnostic. Missing paths are not filled. The result is UNKNOWN:
this necessary-condition test neither constructs a common affine labeling nor
proves it exists.

| Calibration / control | Result |
|---|---|
| 32 arbitrary p=5 cases | 20 exclusions corroborated by an exhaustive conjugacy oracle; 12 UNKNOWN |
| 32 planted p=5 affine cases | No false exclusions |
| 16 dense affine plants | No false exclusions |
| 16 dense injected non-affine violations | 16/16 contradiction certificates recovered |
| 16 sparse full-length, overlap-preserving plants | No false exclusions |
| Global label permutation | Real UNKNOWN status preserved |
| 32 per-panel specificity controls, full windows | 8 excluded; 24 UNKNOWN |

The independent checker does not import the experiment. It reconstructs
observed partial maps from data/corpus.json, enumerates the same words, and
exhaustively compares all partial-map pairs instead of using the runner's
agreement index. It reproduces both real UNKNOWN results and every control
status on both splits, and verifies direct certificates for all 16 injected
violations.

The control comparison is not a p-value or affirmative evidence for the affine
model. It is a limited sensitivity check with previously selected windows and
incomplete preservation of cross-panel literal matches. No hidden key,
plaintext, or frozen prediction is recovered. The corpus was already inspected.

Full hashes and settings are in results/affine_compositions.json, SHA-256
`039edfda5b5de4b1d80ad42f8c989d7fd75d11fc8986c70965dab80da4214fcd`.

Next discriminating question: can exact finite-field parameter elimination
recover a bijective common affine labeling or exclude all 82^3 slope triples?
That would require a new preregistered budget, matched controls, and genuine
key-recovery calibration; this short-word test does not answer it.
