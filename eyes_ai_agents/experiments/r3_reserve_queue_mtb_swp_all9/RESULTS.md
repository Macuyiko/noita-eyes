# First-Ever Reserve-Queue (`RS02 F1/D8`) + Complete All-83-Stride `Move-to-Back` & `Swap(p, X)` 9-Panel + `W1S` Arbitrary-`P_0` Hybrid Sweep (`N1604`)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed; zero-based, header-inclusive, half-open).
- **Model & Scope**: Right-action local-card-move + Space-shuffle hybrids on `Z_83` (arbitrary unknown `P_0 in S_83`, `K=27`: Space `0`, letters `1..26`, `no_adj=True`, `max_wlen=12`, **ZERO header assumptions** — body starts at pos `1` of each panel):
  - **Letter (`p in 1..26`)**: `P_{t+1} = P_t o L(p) o R^s`, `s in [0..82]` (`s=0` = no rotation!), where `L(p)` is:
    - **`RQ` (Reserve-Queue, `RS02 F1/D8`, FIRST TIME EVER TESTED):** `Q[p]=P[27], Q[27..81]=P[28..82], Q[82]=P[p]`.
    - **`MTB` (Move-to-Back, `N1343 D3B_HYB`):** `Q[p..81]=P[p+1..82], Q[82]=P[p]`.
    - **`SWP` (`Swap(p, X)`, `N1343 D3A_HYB` for `X in {82, 27, 41}`):** `Q[p] <-> Q[X]`.
  - **Space (`p == 0`)**: `SP_ONLY_B` (`P_{t+1} = P_t o B`) and `SP_LOCAL_THEN_B` (`P_{t+1} = P_t o L(0) o B`).
  - **Two-Stage Sound Exact Solver**:
    - **Stage A (ZERO isomorph assumptions):** Sequential 9-panel (`E4, W4, E5, E3, W3, W2, W1, E2, E1`) 1-card 83-bit slot-mask propagation + singleton-slot collision pruning (`cap=300k–400k`).
    - **Stage B (on Stage-A survivors only):** Exact `W1S` (`W1[33:57) ~ W1[63:87)`) `z`-equality + `19`-card bijection slot-mask intersection (`cap=500k`).
  - *Important caveat*: Any `SAT` count below is a **coarse 1-card space-bit relaxation survivor** (NOT a verified full-`p_t` decryption witness; treated strictly as `UNKNOWN` pending full-`p_t` / cross-panel audit).

## Mandatory Unit Tests & Planted Calibrations (`9/9` PASS)
- Exhaustive `rot83_right(lo, hi, r)` (`83 x 83`) & De Bruijn `64`-bit `tzcnt` unit tests: **PASS**.
- `CALIB1 RQ ONLYB s=0 FO`, `CALIB2 RQ LOCTHENB s=27 M0`, `CALIB3 MTB ONLYB s=0 FO`, `CALIB4 MTB LOCTHENB s=27 RV`, `CALIB5 SWP82 ONLYB s=0 FO`, `CALIB6 SWP27 ONLYB s=0 FO`: all `6/6` returned **`status=1`** across all `9` planted panels.
- `CALIB7 W1S RQ s=0 FO`, `CALIB8 W1S MTB s=0 FO`, `CALIB9 W1S SWP s=0 FO`: all `3/3` returned **`status=1`** on planted `W1` with exact 24-char repeated passage.

## Results (`701.3s` total)

| Group | Rules | Stage-A `NO` | Stage-A+B `NO` | Rate | Coarse `SAT` (`UNKNOWN`) | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `RQ_ONLYB_CAT43_ALL83` | `3,569` | `3,466` | `3,476` | `97.39%` | `29` | `64` | `65.0s` |
| `RQ_LOCTHENB_CAT43_ALL83` | `3,569` | `3,496` | `3,504` | `98.18%` | `23` | `42` | `42.0s` |
| `RQ_ONLYB_NC237_6S` | `1,422` | `1,350` | `1,356` | `95.36%` | `0` | `66` | `17.3s` |
| `RQ_ONLYB_PRNG10_S0` | `3,297` | `3,286` | `3,288` | `99.73%` | `0` | `9` | `32.1s` |
| `RQ_LOCTHENB_PRNG10_S0` | `3,297` | `3,285` | `3,289` | `99.76%` | `0` | `8` | `32.4s` |
| `MTB_ONLYB_CAT43_ALL83` | `3,569` | `2,203` | `2,234` | `62.59%` | `256` | `1,079` | `76.5s` |
| `MTB_LOCTHENB_CAT43_ALL83` | `3,569` | `2,098` | `2,135` | `59.82%` | `214` | `1,220` | `70.0s` |
| `MTB_ONLYB_PRNG10_S0` | `3,297` | `2,609` | `2,627` | `79.68%` | `136` | `534` | `30.9s` |
| `SWP82_ONLYB_CAT43_ALL83` | `3,569` | `3,514` | `3,519` | `98.60%` | `1` | `49` | `37.3s` |
| `SWP27_ONLYB_CAT43_ALL83` | `3,569` | `3,500` | `3,504` | `98.18%` | `2` | `63` | `48.6s` |
| `SWP41_ONLYB_CAT43_ALL83` | `3,569` | `3,453` | `3,459` | `96.92%` | `3` | `107` | `52.3s` |
| `SWP82_ONLYB_PRNG10_S0` | `3,297` | `310` | `331` | `10.04%` | `135` | `2,831` | `194.4s` |
| **Grand Total** | **`39,593`** | **`32,570` (`82.26%`)** | **`32,722`** | **`82.6459%`** | **`799`** | **`6,072`** | **`701.3s`** |

### Key Highlights
- **Reserve-Queue (`RS02 F1/D8`):** `14,913 / 15,154` (`98.41%`) exact `NO`, with **`0` coarse SATs at `s=0` across all `3,577` `B`s (`CAT43 + NONCAT237 + PRNG10`)** (`99.74%` NO on `PRNG10 s=0`!). All `52` coarse `CAT43` SATs occur at small-return strides (`s in {55, 69, 76}`) where `(82 - s) mod 83 in [6..27]` lets `c_t` re-enter `[1..26]` in 1–2 steps.
- **`Swap(p, X)` (`CAT43 x all 83` strides):** `10,482 / 10,707` (`97.90%`) exact `NO`, **`0` coarse SATs at any `s != 0`** (only `6` coarse SATs total, all at `s=0`).

## Scope & Revisit Conditions
- `799` coarse 1-card space-bit relaxation survivors and `6,072` `CAP` rules remain strictly `UNKNOWN` (not excluded and not verified full-`p_t` witnesses).
- Reopen with coupled cross-panel `H5`/`H1` + full-`p_t` MRV-DFS on the `799` coarse survivors, `K != 27`, `no_adj=False`, `max_wlen > 12`, or arbitrary unstructured `B in S_83`.
