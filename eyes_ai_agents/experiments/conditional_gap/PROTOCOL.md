# N15 — does distance-four excess survive known repeated contexts?

## Question and fixed conditional model

The publicly attributed Analytical Overview reports26 within-panel equal-symbol
pairs at distance4 and suggests a short-cycle/autokey clue. This is an already
exposed, retrospectively selected feature, not a fresh discovery. Test whether
it remains unusually large after preserving contexts that could explain it.
No plaintext alignment or encryption family is assumed or fitted.

Sole analysis input data/corpus.json, all1036symbols, zero-based header-inclusive
half-open coordinates. Fix every cell of each maximal cross-panel literal run
of length>=4. Also fix every cell in the twelve data/relations.json windows,
and these explicit published Analytical Overview contexts:

```text
E1[40:51],E1[68:79]             A1/A2
W1[34:60],W1[64:90]             G1/G2 (enclose B1/B2)
E2[39:71],E2[74:106]            registered extended H1/H2
W2[18:32],E3[24:38],W3[23:37]  C1/C2/C3
E4[37:69],W4[39:71],E5[38:70]  extended D contexts
E4[68:102],W4[71:105],E5[69:99] registered extended F contexts
```

Contexts are ciphertext regions, NOT assertions of equal plaintext. Some
published triple isomorphs are disrupted; fixing all their cells preserves
those disruptions too. Overlapping windows do not count as replications.
The mask is chosen from explicit old/public regions and an exact literal-copy
rule, not optimized to explain lag4. Record every interval/fixed index.

Conditional controls independently uniformly permute only UNFIXED cells within
each panel, rejecting samples with adjacent equal symbols. This preserves the
full per-panel histogram, all fixed literal copies/motif patterns and the
observed no-double constraint. It does NOT preserve arbitrary additional long
patterns elsewhere; conclusions are conditional sensitivity, not an exhaustive
null for every possible cipher. Do not use global label renaming as the null:
it would preserve every gap count by construction (C03's invalid-control trap).

## Statistic, falsifier, budget and evaluation

For lags1..40, count within-panel pairs(c[i]==c[i+lag]); partition into both
endpoints fixed versus at least one endpoint free. Primary statistic is the
lag4 FREE-ENDPOINT count, summed over all nine panels. Lag4/fixed mask are
frozen now. Compute first-three-panel and remaining-six-panel counts as
descriptive retrospective strata, never independent replications or held-out
discovery. No fitting/key selection, and no claim that this test predicts
plaintext. All actual target data and the published count have been inspected.

Draw exactly2048 complete nine-panel conditional controls, seed2026102714.
At most10000 independent histogram-preserving proposals PER panel/draw; if a
draw exhausts that cap, report UNKNOWN_CONTROL_SAMPLING, never exclusion.
Use the same fixed lag/mask/statistic pipeline on target/controls. Report
empirical ranks, range, mean and variance for ALL40 lags (no post-hoc choice
of a better-looking lag or mask). No discovery p-value: source feature, mask
and target were already exposed/selected. A possible residual lead requires
the target lag4 free-endpoint count to exceed at least99% of the2048 controls;
otherwise this test supplies no independent distance-four mechanism signal.
Even a lead would need a separately frozen mechanism/recovery experiment.

## Capability checks before interpreting target rank

- Independently recompute every target/control gap count by enumerating equal-
  label position pairs and grouping their distance, not the sliding comparison.
- Verify every control preserves fixed cells, panel histogram and no doubles;
  report free-cell change fractions to demonstrate controls are nondegenerate.
- Four separate conditional draws(seed+10000+i) become planted positive controls.
  Preserve fixed cells, histograms and no doubles. Using at most200000 uniformly
  sampled free-cell swap proposals per plant, accept only moves that increase
  the global lag4 free-endpoint count until exactly12 new pairs are planted.
  This is declared synthetic signal generation, not fitting/selection on real
  or null data. Freeze the resulting plant then require its count above99%
  of the SAME conditional-control reference. If this cannot be generated or
  detected, report capability failure/UNKNOWN, not absence of target signal.
- Tiny oracle: enumerate all distinct free-cell permutations of four frozen
  toy panels, filter no doubles and compare the direct/pair distance counters
  and conditional sampler's support. Toy data never replace analysis corpus.

Budget:2048null draws,four positives,40frozen lags; zero model/key fitting on
target and controls. Do not change fixed regions, lag range, threshold or
plant strength after evaluation. Stop after independent audit, record exact
corpus/mask/code/protocol/source/result hashes and ledger scope, then run
python -B verify.py. This is a clue-quality discriminator, not a solution or
cipher-family exclusion. The full mechanism/key/meaningful-plaintext objective
remains active and unfinished.

## Public-source reference and exposure

https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/export?format=txt
Fetched through web tools before this protocol; cache original source bytes
with attribution if the fixed URL is accessible. An acquisition failure is
retained, not replaced silently. Source claims are not game-build authentication.

### Pre-evaluation coordinate correction

Before generating any null/positive draw or evaluating the target statistic,
source-anchor preflight found the initial G1/G2 table had used body-coordinate
starts33/63 as if header-inclusive. The source's actual26-value G1/G2 strings
start at W1 full positions34/64, so the corrected full intervals are[34:60]
and[64:90]. This explicit +1 coordinate conversion is not mask tuning after
an outcome; no residual statistic has been computed. The runner must verify
both complete26-value published strings, and first-four-value anchors for all
other explicit regions, against the canonical corpus before doing analysis.
