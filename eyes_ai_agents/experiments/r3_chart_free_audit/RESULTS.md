# N1049: Chart-Free (Arbitrary-P0, Arbitrary-G) Structural & Lag-Spectrum Audit of R3 Ciphers

Sole canonical corpus: `data/corpus.json` (`1,036` full / `1,027` body cells; zero-based, header-inclusive, half-open intervals; external `raw[0]`). Exploits the exact `P_0`-invariance of the within-panel repeat graph in `R3` (`c_t = P_t[p_t]`, `P_{t+1} = P_t o (G if p_t == 0 else R_s)`).

Independent auditor `check.py` (without importing `run.py`) independently verifies all hashes, all `82` primal-dual forced-space bounds (`K = 27` and `K = 37`, `s = 1..41`), `P_0`-invariance on saved samples, control comparisons, and every `GF(83)` edge-disjoint conflict certificate directly against `data/corpus.json` (`AuditSHA256=420d3388a1e13223a4e717d94880e14dfa607a19a7527baa2cd94b441fe3f492`).

## Part A: Exact `P_0`-Free, `G`-Free Forced-Space Lower Bounds (No Plaintext-Equality Hypotheses)

For any `P_0 in S_83`, any `G in S_83`, and any alphabet assignment to `0..K-1`, every within-panel repeat `c_i == c_j` with `d_{j-i}(s) > K - 2` forces at least one space trigger in `[i, j)`.

- **`K = 27` (`s = 27..41`, universal-no-double strides):** Minimum forced spaces on `data/corpus.json` range from **`41` (`4.0%`, `s=36`) to `59` (`5.7%`, `s=34,35`)**, well below natural English/Finnish space density (`~15–19%`) and inside the 32 `N770` control distributions (`K27_s27`: actual `48` vs ctrl `[39, 47, 52]`; `K27_s31`: `50` vs `[43, 49, 54]`; `K27_s37`: `43` vs `[47, 51, 60]`).
  - Note: `s = 27` (`d_2 = 29`) and `s = 28` (`d_2 = 27`) also force a space inside the shared 4-cell bursts `W1[34]==E1[36]==26` and `E4[22]==E5[24]==44` if both panels share `P_t`.
- **`K = 37` (`s = 37..41`, universal-no-double strides):** Minimum forced spaces range from **`20` (`1.9%`, `s=38`) to `38` (`3.7%`, `s=41`)**, matching controls (`K37_s37`: `24` vs `[21, 26, 32]`; `K37_s41`: `38` vs `[37, 42, 51]`).
- **Conclusion:** Unconditional within-panel forced-space lower bounds do **not** rule out any universal-no-double stride of `R3`.

## Part B: Complete `P_0`-Free Lag-1..8 Spectrum Screen (`16` Planted English Corpora per Stride)

Actual `data/corpus.json` body lags `1..8`: **`[0, 5, 9, 26 (11 free), 11, 12, 12, 11]`**. *(Scope note: Part B uses alphabetical slot ordering `' a..z'` / `' a..z0..9'`; arbitrary letter-to-slot permutations change within-word `lag 2`/`lag 3` counts, whereas Part A's bounds are slot-order-independent.)*

- **`K = 37` (`s = 37..41`):**
  - `s = 38, 39, 40, 41` strongly invert `lag 2` and `lag 3` (`med_lags`: `[0,14,5]`, `[0,18,4]`, `[0,21,6]`, `[0,11,4]`; `joint_lag2_lag3_match = 0, 0, 1, 0` of 16).
  - Only **`s = 37` (mirror `46`)** overlaps the actual `lag 2/lag 3` band (`med_lags = [0, 7, 7, 10, 19, 6, 15, 9]`, `joint = 5/16`, though producing a `lag 5 = 19` spike).
- **`K = 27` (`s = 27..41`):**
  - `s = 28` explodes `lag 3 = 41` (`0/16` joint); `s = 36..41` invert `lag 2 > lag 3` (`0..1/16` joint).
  - **Best natural matches to `[0, 5, 9, (11 free), 11, 12, 12, 11]`:**
    - **`s = 29` (`d_2 = 25, d_3 = 4`):** `med_lags = [0, 5, 10, 7, 8, 11, 10, 12]` (`lag2 < lag3`: `13/16`, `joint = 6/16`).
    - **`s = 31` (`d_2 = 21, d_3 = 10`):** `med_lags = [0, 4, 11, 9, 8, 12, 12, 12]` (`lag2 < lag3`: `13/16`, `joint = 8/16`).
    - **`s = 27` (`d_2 = 29, d_3 = 2`):** `med_lags = [0, 2, 9, 7, 10, 9, 10, 10]` (`lag2 < lag3`: `12/16`, `joint = 8/16`).
    - **`s = 34` (`d_2 = 15, d_3 = 19`):** `med_lags = [0, 3, 6, 8, 11, 9, 9, 10]` (`joint = 5/16`).

## Part C: Exact Edge-Disjoint Fixed-Offset Cyclic-Conflict Lower Bounds on `{H1, H3, H5}`

Minimum number of edges that MUST deviate from a shared fixed-offset cyclic shift `q(y) - q(x) = delta_w (mod 83)` (`delta_1 = 35, delta_3 = 3, delta_5 = 5`), proved by explicit source-verified edge-disjoint conflict certificates:

| Subset | Total edges | Disjoint conflict lower bound | Certificate lengths |
|---|---:|---:|---|
| `H5 + H1` | `47` | **`3`** | `[4, 4, 4]` |
| `H5 + H3` | `48` | **`2`** | `[2, 4]` |
| `H1 + H3` | `53` | **`4`** | `[4, 4, 4, 4]` |
| `H1 + H3 + H5` | `74` | **`7`** | `[2, 4, 4, 3, 4, 4, 4]` |

- Even a minimal 2-card swap trigger (`G_SWAP01`, displacing 2 slots per space) easily supplies `>= 7` displaced edges across the ~20+ spaces separating `H1`, `H3`, and `H5`, so sparse-`G` `R3` is **not** excluded by Part C.

## Verification & Scope
- Commands:
  - `uv run --no-project python -B experiments/r3_chart_free_audit/run.py`
  - `uv run --no-project python -B experiments/r3_chart_free_audit/check.py`
- `ResultSHA256=c961cb62b2a2cf38aaee57d1d2905e448bec8dbab887c1e2d47ed6614c211c7c`
- `AuditSHA256=420d3388a1e13223a4e717d94880e14dfa607a19a7527baa2cd94b441fe3f492`
- Chart-free structural and lag-spectrum audit; no actual key, plaintext, language, or arbitrary-`P_0` exclusion claimed.
