# N775 Plan: Re-Sync Burst Algebra on E1/W1 and E4/W4/E5 vs. Non-Front Cooldown Decks

## Context and Motivation
`N770` established 26 post-divergence literal re-sync cells (`5` runs across `E1/W1` and `E4/E5`, `0/32` Euler controls). `N774` showed `ROT1_SWAP` and `MTB` achieve `mean_ic_34 ~ 0.010–0.013` and `resync_cells` up to `46–69` on synthetic 37-char corpora, but did not separate whether those re-syncs occurred on the `E1/W1` (`4+13=17` cells after `8` diffs) and `E4/E5` (`3+3+3=9` cells) segments specifically, or on random overlaps elsewhere.

This experiment resolves two focused questions:
1. **Panel-pair localization of `N774` (`MTB` / `ROT1_SWAP`) re-syncs:**
   Measure on the same `16` synthetic seeds (`775000..775015`) whether `MTB_k1` and `ROT1_SWAP_k1` actually re-sync **`E1/W1[29:33)` + `[37:50)`** and **`E4/E5[25:28)` + `[29:32)` + `[38:41)`** when `[25:29)`, `[33:37)`, `[21:25)`, `[28]`, `[32:38)` have **distinct plaintext** versus **homophone-only perturbations** (same `U(p_t)`).
2. **Exact structural audit of `E1/W1[25:50)` and `E4/W4/E5[21:50)` in `data/corpus.json`:**
   - Extract the complete 3-way equality structure across `(E4, W4, E5)` in `[20:50)`.
   - Test the **homophone-burst hypothesis (`R-B`)**: if `E1/W1[25:29)`, `[33:37)` and `E4/E5[21:25)`, `[28]`, `[32:38)` were homophone substitutions of identical plaintext in the same state, merge `(E1[t], W1[t])` and `(E4[t], E5[t])` and count:
     (a) forced class sizes and distinct class count (`<= 83`),
     (b) how many adjacent pairs `(c_t, c_{t+1})` in `data/corpus.json` fall into the same merged class (testing whether `R-B` forces same-class adjacent pairs), and
     (c) whether `H3`, `H5`, `H1` preserve or split those merged classes.

## Falsifier / Stop Rules
- All `data/corpus.json` positions are zero-based, header-inclusive, half-open intervals; retrospective descriptive/generative checks only, no key or plaintext claim.
- If `MTB` / `ROT1_SWAP` produce `0/16` re-syncs on `E1/W1[37:50)` (`13` cells) under distinct-word bursts, then single-card `MTB`/`ROT1_SWAP` cannot explain `E1/W1`'s actual 13-cell literal re-sync without homophonic or state-preserving bursts.
- Total runtime budget: `< 30` seconds. No parameter retuning after evaluation.
