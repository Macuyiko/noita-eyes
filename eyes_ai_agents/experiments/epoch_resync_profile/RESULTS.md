# N771: Epoch-Pullback, Gapped-Isomorph Scan, and Cooldown-Homophony Generative Fingerprint

## Summary
Deterministic target audit on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals; all target data previously exposed) and synthetic generative fingerprint comparison of three 37-symbol (`a-z0-9 `) LRU-cooldown homophonic models (`16` seeds each `771000..771015`, no target key fitting):

1. **Actual 34-cell sliding IC and `N770` control comparison:**
   - Actual corpus (`739` windows): `min = 0.003565`, `median = 0.010695`, `mean = 0.011658`, `max = 0.026738` (uniform `1/83 = 0.012048`).
   - `N770` 32 Euler controls: `mean_ic_34` range `[0.010758, 0.012666]`. Thus actual local IC stays flat near `1/83` everywhere, with no high-IC monoalphabetic pockets.

2. **Pullback and gapped-isomorph audit (`data/corpus.json`):**
   - Substituting `E1[29:50)` for `W1[29:50)` against `E2[34:55)` (`H5` left-aligned 21 cells) produces **zero bijection conflicts** (`E1_29_50_vs_E2_34_55_break = null`), even though `E1[33:37) = [40, 51, 65, 26]` differs from `W1[33:37) = [25, 26, 54, 20]`.
   - `W1[29:57)`/`E1[29:50)` sync segments `[29:33)` and `[37:50)` are value-disjoint from the differing `[25:29)` and `[33:37)` segments (`true` on both).
   - Pulling `E2[34:71)` back via `phi_5^{-1}` (`W1[29:57)~E2[34:62)`) covers `29/37` cells; pulling `E2[74:106)` back via `phi_5^{-1} o phi_1^{-1}` covers `24/32` cells.
   - Gapped deranged isomorph scan (`gap 1..4, matched >= 28, R >= 7`): actual corpus finds 9 hits, led by `W4[25:47) + gap 1 + W4[48:67)` vs `E5[24:46) + gap 1 + E5[47:66)` (`matched=41, distinct=34, R=7`). **However, `32/32` `N770` Euler controls also produce gapped `R >= 7` hits**, so `1..4`-gap `R >= 7` isomorphs do not separate from bigram/anchor controls.

3. **Generative fingerprint comparison (`G1`, `G2`, `G3` on synthetic 37-char corpora planting `E1/W1`, `E4/E5`, `H3`, and `H5` geometry):**
   - **`G1` (Static `83->37` LRU-cooldown homophony):** `mean_ic_34 = 0.029708`, median lags `(0, 0, 1, 5)`, `max_R = [2, 4]`, `resync_cells = [3, 47]`. **Falsified:** local IC is ~2.5x too high, `lag 2/3/4` are far too suppressed, and `max_R` never reaches 7.
   - **`G2` (Rare-trigger epoch permutation + `83->37` LRU-cooldown homophony):** `mean_ic_34 = 0.022094`, median lags `(0, 1, 1, 4)`, `max_R = [2, 4]`, `resync_cells = [3, 41]`. **Falsified:** local IC remains ~2x too high, `lag 2/3/4` are too suppressed, and global-LRU homophone drift breaks `R=7` on planted repeated passages.
   - **`G3` (Equivariant `83`-card `emit-before-update` MTF deck with 2–3 LRU slots per 37-char symbol):** `mean_ic_34 = 0.014146` (matches flat IC near `1/83`), median lags `(0, 10, 7, 12)`, `max_R = [2, 5]`, `resync_cells = [0, 41]`. Closer on flat IC (`0.0141`), **but** uncoupled `MTF` updates break conjugate state alignment across `E4/W4` prefixes (`max_R <= 5`) and yield `lag 2 > lag 3` (`10 > 7`) rather than actual `(5 < 9)`.

## Implications for Next Work
- **Static or rarely-stepped 37-symbol homophony with LRU selection (`G1`, `G2`) is directly ruled out by the flat `0.011658` sliding 34-cell IC** (any cipher that stays in a `<=37`-character homophonic alphabet for 34 steps produces `IC_34 >= 0.022` unless it rotates symbols across a larger state space every step, as `G3` does).
- To match **both** flat `IC_34 ~ 0.0117` **and** `R = 7` conjugate isomorphs (`H3`, `H5`) **and** `E1/W1` (`[29:33)`, `[37:50)`) / `E4/E5` (`[25:28)`, `[29:32)`, `[38:41)`) re-syncs, a stateful cipher must either:
  1. Have **conjugate-preserving transitions across differing prefixes** (or rare/finite-order state resets so `E4[68]` and `W4[71]` land in conjugate states), or
  2. Have **position-keyed / non-cumulative state** (where `[25:29)`, `[33:37)`, `[28]` do not desynchronize subsequent positions) combined with a flat-IC polyalphabetic mechanism outside the `Z/83Z` cyclic exclusions of `N770`.

## Verification
- Independent checker (`check.py`, without importing `run.py`): verifies all input/control/plan/code hashes, independently recomputes all 739 sliding 34-cell IC values, verifies every gapped isomorph witness against `data/corpus.json`, verifies `E1_29_50_vs_E2_34_55_break`, verifies `lag 1 = 0` across all 48 synthetic outputs (`16` each `G1/G2/G3`), and confirms a negative damaged-witness check fails.
- Commands:
  - `uv run --no-project python -B experiments/epoch_resync_profile/run.py`
  - `uv run --no-project python -B experiments/epoch_resync_profile/check.py`
