# N780: High-Period Column-IC Scan (d=61..137) and Slow-Outer Two-Rotor k=2 Cooldown Fingerprints

## Summary
High-period column-IC scan (`d = 61..137`) on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals) vs. `N770`'s 32 Euler controls, plus synthetic generative checks (`16` seeds `780000..780015` each) of slow-outer (`trigger_period = 65`) two-rotor polyalphabetic models with `k = 2` output cooldown:

1. **High-Period Friedman Column-IC Scan (`d = 61..137`):**
   - Calibration (`d = 83` periodic 37-char): `0.093426` at `d=83` vs `0.010067` at `d=82`.
   - On `data/corpus.json`: **`0` periods in `61..137`** exceed the 32 control maxima in either `per_panel_full` (`d=83: 0.010381` vs `ctrl_max 0.024221`; `61..105` max `0.024793` at `d=102` vs `ctrl_global_max 0.049587`) or `per_panel_body` (`d=83: 0.010714` vs `ctrl_max 0.025000`; `61..105` max `0.026316` at `d=102` vs `ctrl_global_max 0.052632`).
   - Combined with `N779`, across the entire range **`d = 2..137`**, `data/corpus.json` exhibits **zero** per-panel periodic column-IC spikes.

2. **Slow-Outer `k = 2` Cooldown Two-Rotor Fingerprints (`16` seeds each):**
   - `TwoRotor_37_k2_slow`: `mean_ic_34 = 0.011622` (matches actual `0.011658`), `15/16` `E1/W1[37:50)` re-syncs, `12/16` `E4/E5[25:28)`, `max_R = [2, 9]` (`2/16 >= 7`), median lags `(0, 0, 10, 11)`.
   - `TwoRotor_83tok_k2_slow`: `mean_ic_34 = 0.010965`, `15/16` `E1/W1[37:50)`, `15/16` `E4/E5[25:28)`, `max_R = [2, 7]` (`2/16 >= 7`), median lags `(0, 0, 11, 12)`.
   - `AffineInner_37_k2_slow` (`g(x) = a*x + b mod 83` inner wheel + slow outer `L_epoch`): `mean_ic_34 = 0.009641`, `14/16` `E1/W1[37:50)`, `14/16` `E4/E5[25:28)`, `max_R = [3, 8]` (`3/16 >= 7`), median lags `(0, 0, 10, 11)`.
   - Strict `k = 2` cooldown drops `lag 2` to `0` (`0 < 10`), bracketing actual `lag 2 = 5 < lag 3 = 9` between `k = 1` (`14–15`) and `k = 2` (`0`).

## Verification
- Independent checker (`check.py`, without importing `run.py`): independently recomputes all `2 x 77 = 154` per-panel IC values (`d = 61..137`) directly from `data/corpus.json`, verifies `lag 1 = 0` across all `48` synthetic outputs, and verifies all hashes.
- Commands:
  - `uv run --no-project python -B experiments/high_period_ic_and_structured_poly/run.py`
  - `uv run --no-project python -B experiments/high_period_ic_and_structured_poly/check.py`
