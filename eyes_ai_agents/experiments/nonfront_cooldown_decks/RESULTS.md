# N774: Non-Front Equivariant Deck Updates with Bounded Cooldown (G3c)

## Summary
Synthetic 37-char (`a-z0-9 `) generative fingerprint comparison of three non-front equivariant `emit-before-update` deck updates (`MTB`, `SWAP_LAST`, `ROT1_SWAP`) with bounded `k`-step output cooldown (`k in {1, 2}`, 16 seeds `774000..774015` each, 96 total runs; no target key fitting):

| Model | `mean_ic_34` | Median lags `(1,2,3,4)` | `lag2` range | `lag3` range | `max_R` range (`>=7`) | `resync_cells` range |
|---|---:|---|---|---|---|---|
| `MTB_k1` | `0.013219` | `(0, 1, 7, 6)` | `[0, 88]` | `[0, 237]` | `[2, 15]` (`7/16`) | `[0, 46]` |
| `MTB_k2` | `0.012102` | `(0, 0, 7, 6)` | `[0, 11]` | `[0, 198]` | `[2, 10]` (`6/16`) | `[0, 46]` |
| `ROT1_SWAP_k1` | `0.010828` | `(0, 14, 9, 7)` | `[0, 41]` | `[0, 58]` | `[2, 8]` (`4/16`) | `[6, 69]` |
| `ROT1_SWAP_k2` | `0.010049` | `(0, 0, 11, 8)` | `[0, 5]` | `[0, 59]` | `[2, 8]` (`2/16`) | `[6, 69]` |
| `SWAP_LAST_k1` | `0.052372` | `(0, 20, 57, 81)` | `[15, 32]` | `[47, 76]` | `[4, 11]` (`6/16`) | `[0, 51]` |
| `SWAP_LAST_k2` | `0.049267` | `(0, 0, 56, 76)` | `[0, 0]` | `[44, 75]` | `[4, 11]` (`6/16`) | `[0, 51]` |

*Reference actual `data/corpus.json` (`N770`, `N771`):* `mean_ic_34 = 0.011658`, lags `(0, 5, 9, 26)`, `max_R = 7`, `resync_cells = 26`.

## Conclusions
1. **`SWAP_LAST` (`D3` swap-with-last) is falsified** as a single-move equivariant `emit-before-update` deck: leaving 81 slots unmoved produces `IC_34 ~ 0.049–0.052` (~4.5x higher than actual `0.0117`) and `lag 3..4` counts of `56..81`.
2. **`MTB` and `ROT1_SWAP` match flat `IC_34` (`0.010–0.013`) and produce `max_R >= 7` (`2–7` of `16` seeds)**, with `ROT1_SWAP` additionally producing non-zero `resync_cells >= 6` on all `16/16` seeds.
3. However, like `MTF` (`N773`), single-slot `MTB` and `ROT1_SWAP` still produce high per-seed lag variance (`lag 3` up to `237` on `MTB`, `59` on `ROT1_SWAP`) whenever frequent characters land on short-cycle positions, and `median_lag4` (`6–8`) remains below actual `lag 4 = 26`.

## Verification
- Independent checker (`check.py`, without importing `run.py`): verifies all helper/plan/code hashes, verifies all `6 x 16 = 96` synthetic runs satisfy `lag 1 = 0`, and recomputes every summary range and `max_R >= 7` count.
- Commands:
  - `uv run --no-project python -B experiments/nonfront_cooldown_decks/run.py`
  - `uv run --no-project python -B experiments/nonfront_cooldown_decks/check.py`
