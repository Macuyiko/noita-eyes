# First-Ever Homophonic Space & Multi-Trigger (`2..6` Slots) 2-Class Deck Ciphers (`Plain`, `PRE-STEP`, & `ZFREE`) (`N1799`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1-homophone-sound + W1[63:93)`), **ZERO `d=0,3,8` pinning**, `cap=200k`. Trigger set `SP_SET` of size `2..6` all invoke `B`; remaining `26` letters invoke `R^s`. Strictly sound for arbitrary non-deterministic Space-homophone choices (differing `E1/W1` cells allowed at `z==1`, narrowing both `x` and `ex` to `img83(f, sp_lo, sp_hi)`).
- **Calibrations (`4/4` PASS):**
  - `CALIB1 HOM2_SP41_PL`: `status=1` (2-homophone Space `{0, 41}` with `E1` emitting alternate Space homophone `41`)
  - `CALIB2 HOM3_SP_PRE`: `status=1` (3-homophone Space `{0, 27, 55}`, `PRE-STEP`)
  - `CALIB3 ZFREE_SP_E_DUAL`: **`strict=0, zfree=1`** (`{0, 5}` Space+E with adjacent triggers + 14-char run)
  - `CALIB4 ZFREE_SP_V5`: `status=1` (`{0, 1, 5, 9, 15, 21}` Space+AEIOU triggering `B`, `ZFREE`)
- **Script:** `scratch/r3_homophonic_space_and_multitrig_2_to_6_zfree_b300.py` (`2,554.5s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (`UNKNOWN`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `P1_HOM2_ALL82_NA26_PL` (`all 82 {0,j}` × `NA26` × `8s`, Plain) | 17,056 | **17,056** | **100.00%** | 0 | 0 | 94.2s |
| `P1_HOM2_ALL82_NA26_PRE` (`all 82 {0,j}` × `NA26` × `8s`, `PRE`) | 17,056 | **17,056** | **100.00%** | 0 | 0 | 93.4s |
| `P2_HOM2_KEY12_B300_PL` (`12` flagship `{0,j}` × `B300` × `6s`, Plain) | 21,600 | **21,600** | **100.00%** | 0 | 0 | 106.9s |
| `P2_HOM2_KEY12_B300_PRE` (`12` flagship `{0,j}` × `B300` × `6s`, `PRE`) | 21,600 | **21,600** | **100.00%** | 0 | 0 | 122.0s |
| `P2_HOM2_KEY12_B300_ZF_PL` (`ZFREE`, `12 {0,j}` × `B300` × `4s`, Plain) | 14,400 | **7,008** | **48.67%** | 0 | 7,392 | 385.5s |
| `P2_HOM2_KEY12_B300_ZF_PR` (`ZFREE`, `12 {0,j}` × `B300` × `4s`, `PRE`) | 14,400 | **6,172** | **42.86%** | 0 | 8,228 | 354.1s |
| `P3_MULTI3..6_B300_PL` (`11` `3..6`-slot sets × `B300` × `6s`, Plain) | 19,800 | **18,856** | **95.23%** | 0 | 944 | 363.9s |
| `P3_MULTI3..6_B300_PRE` (`11` `3..6`-slot sets × `B300` × `6s`, `PRE`) | 19,800 | **18,758** | **94.74%** | 0 | 1,042 | 503.2s |
| `P3_MULTI3..6_B300_ZF_PL` (`ZFREE`, `11` `3..6`-slot sets × `B300` × `4s`, Plain) | 13,200 | **1,334** | **10.11%** | 0 | 11,866 | 513.8s |
| **Grand Total** | **158,912** | **129,440** | **81.4539%** | **0** | **29,472** | **2,554.5s** |

## Conclusions (Model-Conditional)
- **ALL `77,312 / 77,312 (100.0000%)` `no_adj=True` 2-Slot Homophonic-Space / Multi-Trigger rules** (`ALL 82 {0,j}` × `NA26` + `12` flagship × `B300`, Plain & `PRE-STEP`) are exact `NO`, `0` SAT, `0` CAP!
- **`94.7%–95.2%`** (`37,614 / 39,600`) of `3..6`-slot Homophonic-Space / Multi-Trigger `no_adj=True` rules across `B300` Plain & `PRE-STEP` are exact `NO`, `0` SAT; and `14,514 / 42,000` `ZFREE` rules are exact `NO`, `0` SAT (`29,472` CAPs are `UNKNOWN`, not exclusions).
