# N1578 — Word-Length-Dependent Space Shuffles (`Usp(wl)` for `wl = 0..12`: `25,472/25,472 = 100%` NO) & All `324` Unique Exact Zero-Repeat Non-Cyclic Card-Shuffle `U_0` (`R^s o B_a` & `B_a o R^s`) x `43 B_sp` in Plain/UNB0/PRE-STEP (`41,796/41,796 = 100%` NO)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, Plain `K=27`, `no_adj=True`, zero `d=0,3,8` pinning.
  - **Part 1 — Word-Length-Dependent Space Shuffle (`U_let = R^s`, Space applies `Usp(wl)` depending on the exact length `wl in [0..12]` of the preceding word; all shared starting word-lengths `wl_0 in [0..12]` at pos `25` enumerated, `cap=200k`):**
    - `WL_CUT_L_CAT43`: `Usp(wl) = R^{wl*c} o B` for `c in {1, -1, 2, s, -s}` (`43 B x 32s x 5 = 6,880` rules).
    - `WL_CUT_R_CAT43`: `Usp(wl) = B o R^{wl*c}` for `c in {1, -1, 2, s, -s}` (`6,880` rules).
    - `WL_POW_B_280B`: `Usp(wl) = B^{wl}` (apply `B` `wl` times!) across `280 B` (`Cat43 + NonCat237`) x `32s` (`8,960` rules).
    - `WL_SWAP_B_CAT43`: `Usp(wl) = swap(0, wl) o B` and `B o swap(0, wl)` (`43 B x 32s x 2 = 2,752` rules).
  - **Part 2 — All `324` Unique Exact Zero-Repeat Non-Cyclic Card-Shuffle `U_0` (`R^s o B_a` & `B_a o R^s` across all `43` catalog `B_a` x `s in [0..82]` satisfying `U_0([0..26]) cap [0..26] = empty`) x All `43` Catalog `B_sp` (`13,932` rules each in Plain `max_wlen=12`, Unbounded `max_wlen=0`, and `PRE-STEP`, `cap=150k`).**
- **Calibrations (`4/4` PASS):**
  - `[CALIB1 WL_CUT_L FO s35    ]`: `status=1`
  - `[CALIB2 WL_POW_B M0 s27    ]`: `status=1`
  - `[CALIB3 ZR_NONCYC Plain    ]`: `status=1`
  - `[CALIB4 ZR_NONCYC PRE-STEP ]`: `status=1`

## Results (`148.3s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `WL_CUT_L_CAT43` | 6,880 | 6,880 | 100.00% | 0 | 0 | 1.0s |
| `WL_CUT_R_CAT43` | 6,880 | 6,880 | 100.00% | 0 | 0 | 0.9s |
| `WL_POW_B_280B` | 8,960 | 8,960 | 100.00% | 0 | 0 | 2.1s |
| `WL_SWAP_B_CAT43` | 2,752 | 2,752 | 100.00% | 0 | 0 | 0.4s |
| `ZR_NONCYC_U0_PLAIN` | 13,932 | 13,932 | 100.00% | 0 | 0 | 21.9s |
| `ZR_NONCYC_U0_UNB0` | 13,932 | 13,932 | 100.00% | 0 | 0 | 0.3s |
| `ZR_NONCYC_U0_PRE` | 13,932 | 13,932 | 100.00% | 0 | 0 | 26.2s |
| **TOTAL** | **67,268** | **67,268** | **100.0000%** | **0** | **0** | **148.3s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `25,472` word-length-dependent Space shuffle rules and all `41,796` exact zero-repeat non-cyclic card-shuffle `U_0` rules (Plain, `max_wlen=0`, and `PRE-STEP`).
- Other `Usp(wl)` formulas, `OMIT_PREV`, `>=3`-class models, and arbitrary unstructured `(U_0, B)` remain outside scope.
