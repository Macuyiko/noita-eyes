# N779: Periodic Column-IC Scan (d=1..60) and Two-Rotor Polyalphabetic Fingerprint

## Summary
Friedman periodic column-IC scan (`d = 1..60`) on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals) against `N770`'s 32 anchor-preserving Euler controls, plus synthetic generative evaluation (`16` seeds `779000..779015` each) of a two-rotor polyalphabetic model `c_t = L_epoch(g^t(S_0(p_t)))`:

1. **Friedman Periodic Column-IC Scan (`d = 2..60`):**
   - **Calibration:** Synthetic `d=17` non-homophonic periodic gives `0.098555` vs `0.026603` at `d=16`; synthetic `d=22` homophonic (`F2`) gives `0.099161` vs `0.032004` at `d=21`.
   - **`per_panel_full` (within-panel `(panel, t mod d)`):** actual `max = 0.019576` (`d=55`) is **below** control global max `0.025954`; only `d=55` slightly exceeds `ctrl_max` at that `d` (`0.017945`).
   - **`per_panel_body` (`t >= 1` within-panel):** actual `max = 0.019064` (`d=56`) is **below** control global max `0.026562`; only `d=30` (`0.017568` vs `0.016892`) slightly exceeds that `d`'s control max.
   - **`shared_full` / `shared_body` (cross-panel `t mod d`):** rises smoothly from `0.017` (`d=7`) to `0.046` (`d=60`) alongside controls (`0.017 -> 0.044`), reflecting `data/corpus.json`'s `[1:50)` aligned literal prefixes and re-syncs rather than any periodic spike.
   - **Conclusion:** Zero periodic column-IC spike exists anywhere in `d = 2..60`, excluding fixed-period `d <= 60` polyalphabetic ciphers with monoalphabetic (`~0.065+`) or 2–3 homophone (`~0.025+`) columns.

2. **Two-Rotor Polyalphabetic Fingerprint (`c_t = L_epoch(g^t(S_0(p_t)))`, 16 seeds each):**
   - `TwoRotor_37_k1`: `mean_ic_34 = 0.013095` (flat near `1/83`), `e1_w1_37_50_exact = 16/16`, `e4_e5_25_28_exact = 14/16`, `resync_cells = [37, 66]`, median lags `(0, 15, 9, 15)`, `max_R = [2, 5]` (`0/16 >= 7`).
   - `TwoRotor_83tok_k1`: `mean_ic_34 = 0.011464` (matches actual `0.011658`), `e1_w1_37_50_exact = 13/16`, `e4_e5_25_28_exact = 16/16`, `resync_cells = [23, 77]`, median lags `(0, 14, 10, 12)`, `max_R = [2, 7]` (`1/16 >= 7`).
   - Outer-rotor steps (`cnt >= 38`) firing inside the 34/28-cell passages frequently clip `max_R` below `7`, and `k=1` anti-double produces `lag 2 > lag 3` (`14–15 > 9–10`) rather than actual `(5 < 9)`.

## Verification
- Independent checker (`check.py`, without importing `run.py`): recomputes all `4 x 60 = 240` periodic IC values directly from `data/corpus.json`, verifies all `32` synthetic two-rotor outputs have `lag 1 = 0`, and checks all hashes.
- Commands:
  - `uv run --no-project python -B experiments/polyalphabetic_ic_and_two_rotor/run.py`
  - `uv run --no-project python -B experiments/polyalphabetic_ic_and_two_rotor/check.py`
