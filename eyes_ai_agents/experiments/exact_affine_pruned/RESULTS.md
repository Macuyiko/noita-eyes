# Common affine action excluded for the three stated window relations

**No decryption, historical mechanism, key or language is recovered.**

The separately preregistered v2 solver passes its recovery gates, unlike v1,
whose failed gate remains preserved in N03. Exact partial-assignment pruning
recovers the previously failed sparse plant in 411 branch-value tests instead
of exhausting 1,000,000 complete assignments.

| Gate / check | Result |
|---|---|
| Old plus fresh p=5 exhaustive oracle | All 128 cases match (43 excluded, 85 compatible) |
| Old plus fresh dense p=83 recovery | 8/8 keys recover; all frozen synthetic suffix predictions pass |
| Old plus fresh sparse overlapping-window recovery | 16/16 bijections recover and replay |
| Pruning unit checks | 128 random affine-form instances match exhaustive assignments; component embedding and UNKNOWN budget behavior pass |
| Real full-window fit | All 551,368 slope triples linearly inconsistent; zero branch tests needed |
| Global label-permutation check | Same exclusion |
| Eight per-panel specificity controls | All excluded |

The real model is exactly one shared bijection q and three affine maps over
F_83, with constant slope/intercept on each of:

- E2[39:71] -> E2[74:106]
- E4[57:90] -> E5[58:91]
- E4[68:102] -> W4[71:105]

Coordinates are zero-based, header-inclusive, half-open. All 1,036 corpus
symbols are loaded and validated; only these named relations constrain the
model. They involve 70 labels in two connected components (68 and 2).

The independent audit imports no solver code. It regenerates all synthetic
inputs, verifies hashes and replays every recovered key. For the real data,
global relabeling and every control, it constructs a different DFS tree on the
largest component and uses determinant/Cramer's-rule consistency checks, not
the solver's RREF implementation. For the real 68-label component, ALL 551,368
slope triples are inconsistent even before enforcing label injectivity. This
independently verifies the narrow exclusion.

Commands:

```text
uv run --no-project --with numpy python -B experiments/exact_affine_pruned/run.py
uv run --no-project --with numpy python -B experiments/exact_affine_pruned/test_pruning.py
uv run --no-project --with numpy python -B experiments/exact_affine_pruned/check.py
```

Exact artifact SHA-256:

- results/exact_affine_pruned.json:
  `c41fcf18c6ef7d5c40b1ad1c32d0d57064d4ba5905b8509469eb033348f8338a`
- results/exact_affine_pruned_audit.json:
  `65f18caea5e0cbbf6bff71504cc813256c271e05a6bf6c62a9ef37586e109b2c`

Limitations: no real holdout exists; all named cells were used for fitting and
the corpus/alignments were already inspected. Controls also fail and furnish
no distinctive positive signal or p-value. This result excludes ONLY a common
conjugated AGL(1,83) action on the specified constant-window relations. It does
not exclude arbitrary dynamic alphabets, different window policies, larger
permutation groups, other representations, or ciphers that do not imply these
relations. N02 remains a correct UNKNOWN short-word test; it is not retroactively
renamed a successful exclusion. The full puzzle remains unsolved.
