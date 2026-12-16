# N15 — no residual distance-four lead at the frozen criterion

**Retrospective clue-quality result, not a cipher exclusion or decryption.**

The full 1,036-symbol canonical corpus reproduces the published **26** equal
within-panel pairs at distance4. Of these, **15** have both endpoints in the
frozen known motif/literal-copy regions and are present in every conditional
control. The other **11** have at least one free endpoint.

Across 2,048 conditional controls, free-endpoint distance-four counts have:

| Measurement | Value |
|---|---:|
| Mean |6.0391 |
| Standard deviation |2.3882 |
| Range |0–15 |
| Controls strictly below target 11 |1,965/2,048 =95.9473% |
| Controls equal to target 11 |40 |
| Controls strictly above target 11 |43 |

The target does **not** reach the preregistered 99% strict-rank criterion.
Residual enrichment remains; this does not prove it is absent, accidental or
irrelevant. It says this test supplies no sufficiently strong new short-cycle
lead beyond the already observed contexts. Do not treat all 26 occurrences as
independent evidence in addition to the repeated motifs.

The descriptive first-three-panel stratum has 1 residual pair (null mean 1.1382),
and the remaining-six-panel stratum has 10 (null mean 4.9009). These were exposed
retrospective strata, not unseen predictions or independent replications. No
post-hoc lag/stratum/mask is substituted for the frozen primary test. All 40
lag summaries are retained in the JSON report.

## Structure preservation and capability

The mask fixes 534 cells and leaves 502 free. Every control preserves:

- Every fixed literal copy and published motif cell, including disrupted
  patterns, without assuming equal plaintext.
- Every full per-panel symbol histogram and panel length.
- The absence of adjacent equal symbols.

Between 93.6% and 99.4% of free cells change in each control, so the sampler is
not a global relabeling that would preserve the measured gap count trivially.
It does not preserve arbitrary additional long patterns outside the frozen
contexts; inference is conditional on this explicitly limited model.

All four separately seeded positive constructions preserve the same fixed
cells/histograms/no-doubles and add exactly12 free-endpoint distance-four
pairs. Their final counts 17, 18, 22, 16 all pass the 99% detection gate. A tiny
exhaustive permutation oracle confirms the sampler's valid support.

The independent auditor uses equal-label position-pair enumeration, not the
runner's sliding comparisons. It independently reconstructs maximal literal
runs, verifies the complete mask, regenerates every conditional draw, checks
all 2,048×40 counts and invariants, replays each positive construction using
whole-row rather than local score deltas, and recomputes all ranks/verdicts.

## Coordinates, source boundary and exposure

Corpus coordinates are zero-based, header-inclusive, half-open. Pre-evaluation
source-anchor checking caught two W1 body/full coordinate conversions: the G1
and G2 intervals are full [34:60] and [64:90], not [33:59]/[63:89]. This was corrected
and recorded before any null draw or residual statistic, not tuned after an
outcome. Both complete 26-value source strings and every other region's first
four values were checked against the canonical corpus.

The author-attributed original Analytical Overview export is cached with exact
URL/retrieval metadata in resources/receipt.json. Its SHA-256 is
`8ba36129b1b17449c1c41c0ee3dc8ed06a1cca2c06793c4ade679b75fb7c1b36`.
It is an analytical source, not authenticated game-build or encryption evidence.
No explicit redistribution license was established for this cached document;
review permissions before redistributing it.

The feature, target and context-selection rules have all been exposed. These
empirical ranks are **not discovery p-values**. Overlapping windows do not
increase independent sample size. No language, key or plaintext was fitted.

## Reproduce

```text
uv run --no-project python -B experiments/conditional_gap/prepare.py
uv run --no-project python -B experiments/conditional_gap/run.py
uv run --no-project python -B experiments/conditional_gap/check.py
```

- results/conditional_gap.json SHA-256:
  `45327159476eb2f6acae0f6d3eb70fb3b1b7929396338bcefd28106fbbb44c4b`.
- results/conditional_gap_audit.json SHA-256:
  `cc4fe125a4c609fefbf5d785ef169e043dd15604eb1850506c55ab54a269dbdc`.

Exact corpus/context/mask/code/protocol/source hashes and all seeds are in the
report. This narrows the evidential value of a proposed clue; it does not
identify or exclude a historical cipher. The full solution remains unrecovered.
