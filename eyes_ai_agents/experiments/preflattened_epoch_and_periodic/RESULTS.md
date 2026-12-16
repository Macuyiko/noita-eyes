# N777: Pre-Flattened Rare-Epoch (F1), Bounded-Cooldown Periodic d>=22 (F2), and Anti-Double Rare-Epoch (F3)

## Summary
Synthetic generative evaluation (`16` seeds `777000..777015` each, `64` runs total; no target key fitting) on the frozen 9-panel template with planted `E1/W1`, `E4/E5`, `E4/W4` (`+3`, 34 cells), and `W1/E2` (`+5`, 28 cells) geometry:

| Model | `mean_ic_34` | Median lags `(1,2,3,4)` | `max_R` range (`>=7`) | `E1/W1[37:50)` exact (`13/13`) | `E4/E5[25:28)` exact | `resync_cells` range |
|---|---:|---|---|---|---|---|
| `F1_bigram83_rare_epoch` | `0.020919` | `(0, 26, 21, 31)` | `[2, 8]` (`1/16`) | `14/16` | `13/16` | `[23, 72]` |
| `F2_periodic_d22_k1` | `0.013382` | `(0, 13, 12, 12)` | `[2, 2]` (`0/16`) | `16/16` | `15/16` | `[31, 115]` |
| `F2_periodic_d29_k1` | `0.012045` | `(0, 9, 11, 11)` | `[2, 2]` (`0/16`) | `16/16` | `16/16` | `[31, 115]` |
| `F3_char37_rare_epoch_k1` | `0.062072` | `(0, 52, 74, 74)` | `[4, 6]` (`0/16`) | `13/16` | `13/16` | `[25, 160]` |

*Reference actual `data/corpus.json` (`N770`, `N771`):* `mean_ic_34 = 0.011658`, lags `(0, 5, 9, 26)`, `max_R = 7` on both `E4/W4` and `W1/E2`, `resync_cells = 26`.

## Conclusions
1. **Independent-phase periodic ciphers (`F2`, `d = 22, 29`) are falsified as explanations of `R = 7`:** while matching flat `IC_34` (`0.0120–0.0134`) and `16/16` re-syncs, independent tables `S_{t mod d}` collapse `max_R` strictly to `2` across all `32/32` runs (`0/32 >= 3`).
2. **Deterministic `k=1` 37-char rare-epoch homophony (`F3`) is falsified:** `mean_ic_34` rises to `0.062072` (~5.3x actual `0.0117`) and `lags (0, 52, 74, 74)`.
3. **83-token bigram rare-epoch (`F1`) remains ~1.8x too high in `IC_34` (`0.020919`, `lag 2 = 26`)** and only reaches `max_R >= 7` once (`1/16`).
4. **Combined with `N771–N776`:** Only per-step rotating/shuffling `83`-state mechanisms (like `G3b`/`G3c` `emit-before-update` decks) simultaneously match flat `IC_34 ~ 0.012` and `max_R >= 7` across conjugate `+3`/`+5` passages—highlighting that explaining the `E1/W1` / `E4/E5` re-sync bursts without static-class collapse (`N776`) is the key open structural constraint.

## Verification
- Independent checker (`check.py`, without importing `run.py`): verifies all helper/plan/code hashes, verifies all `64/64` outputs have `lag 1 = 0`, and recomputes all `R >= 7` and localized re-sync counts.
- Commands:
  - `uv run --no-project python -B experiments/preflattened_epoch_and_periodic/run.py`
  - `uv run --no-project python -B experiments/preflattened_epoch_and_periodic/check.py`
