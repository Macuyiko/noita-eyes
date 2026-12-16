# Experiment `r3_nonrot_letter_shuffle_u0_agl83_and_cat43_2c` (`N1779`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Major 2-Class blind-spot closure — **Non-Rotation Ordinary Letter Shuffles `U_0`** (`U_0 != R^s`) in arbitrary-`P_0` right-action 83-card deck ciphers (`K=27`, Space=`0`, Letters=`1..26`) satisfying the exact zero-repeat condition `U_0([0..26]) cap [1..26] == empty` (guaranteeing `lag1 = 0` across ALL `L->L` and `L->Sp` transitions!).
  - **Part 1 — ALL `53` exact zero-repeat non-rotation `AGL(1, 83)` `U_0(x) = (m*x + s) mod 83` (`m != 1`):**
    Exact exhaustive census yields `m in {2 (FARO_OUT): 5, 41: 6, 42 (FARO_OUT_INV): 6, 81: 5, 82 (REV): 31}` (`53` total). Paired with non-affine Space shuffles `B300` (`NA26 + NC194 + NEW80`, Plain & `PRE-STEP`), `NA26` (`ZFREE`), and `3,297` `PRNG10` on `12` canonical `U_0` covering every multiplier `m` (all pairs `<U_0, B>` escape `N1759`!).
  - **Part 2 — ALL `352` unique exact zero-repeat cut-shifted `CAT43` `U_0 = R^s o B_1` and `B_1 o R^s` (excl. pure `R^s`):**
    Exact census across all `43 × 83 × 2` cut-shifts yields `352` unique `U_0` across `15` `CAT43` families (`REV_HALF0/1`: 62 each, `MONGEAN_INV_0/1`: 36 each, `MONGEAN_0/1`: 34 each, `REV`: 31, `FARO_IN`: 12, `FARO_IN_INV`: 10, `JOSEPHUS_2`: 8, `FARO_OUT`: 6, `MILK_FWD`: 6, `FARO_OUT_INV`: 5, `MILK_INV`: 5, `PILES_2_REV`: 5). Paired with:
    1. **Exact Dual of Standard 2-Class (`Shuffle-on-Letter U_0 + Pure Cut-on-Space R^k`):** ALL `82` nonzero cuts `R^1..R^82` (Plain, `PRE-STEP`, and `21` cuts in `ZFREE`!).
    2. **Double-Shuffle `CAT43` (`U_0` × ALL `43` `CAT43` `B_2`):** Plain & `PRE-STEP`.
    3. **Broad Non-Affine `B274` (`NC194 + NEW80`):** `20` diverse non-affine `CAT43` `U_0`s (Plain & `PRE-STEP`).
- **Solver:** Exact Cluster-1 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, zero `d=0,3,8` pinning, `cap=200k` (`no_adj=True, max_wlen=12` for Plain/`PRE-STEP`; `no_adj=False, max_wlen=99, max_adj=3` for `ZFREE`).
- **Calibrations (`5/5` direct planted arbitrary-$P_0$ PASS):**
  - `CALIB1 AGL83_REV + M0 PL` -> `status=1`
  - `CALIB2 AGL83_FO + MK PRE` -> `status=1`
  - `CALIB3 DUAL M0_U0 + R13 PL` -> `status=1`
  - `CALIB4 DUAL FI_U0 + R41 PRE` -> `status=1`
  - `CALIB5 DUAL ZFREE DS` (double-space on `REV_HALF0 o R^s + R^27`) -> `strict=0, zfree=1`

## Results (`540.4s` total)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `AGL83_U0_B300_PLAIN` (`53` `AGL` `U_0` × `B300`) | 15,900 | 15,900 | 100.00% | 0 | 0 | 41.7s |
| `AGL83_U0_B300_PRE` (`53` `AGL` `U_0` × `B300`) | 15,900 | 15,900 | 100.00% | 0 | 0 | 46.0s |
| `AGL83_U0_NA26_ZFREE` (`53` `AGL` `U_0` × `NA26`) | 1,378 | 1,378 | 100.00% | 0 | 0 | 22.4s |
| `AGL12_U0_PRNG10_PLAIN` (`12` `AGL` `U_0` × `3,297` `PRNG10`) | 39,564 | 39,564 | 100.00% | 0 | 0 | 114.1s |
| `CAT43_U0_DUAL_R82_PLAIN` (`352` `CAT43` `U_0` × `82` cuts `R^k`) | 28,864 | 28,864 | 100.00% | 0 | 0 | 76.4s |
| `CAT43_U0_DUAL_R82_PRE` (`352` `CAT43` `U_0` × `82` cuts `R^k`) | 28,864 | 28,864 | 100.00% | 0 | 0 | 61.2s |
| `CAT43_U0_DUAL_R21_ZFREE` (`352` `CAT43` `U_0` × `21` cuts `R^k`) | 7,392 | 7,392 | 100.00% | 0 | 0 | 38.9s |
| `CAT43_U0_CAT43_B_PLAIN` (`352` `CAT43` `U_0` × `43` `CAT43`) | 15,136 | 15,136 | 100.00% | 0 | 0 | 43.2s |
| `CAT43_U0_CAT43_B_PRE` (`352` `CAT43` `U_0` × `43` `CAT43`) | 15,136 | 15,136 | 100.00% | 0 | 0 | 49.0s |
| `CAT20_U0_B274_PLAIN` (`20` `CAT43` `U_0` × `B274`) | 5,480 | 5,480 | 100.00% | 0 | 0 | 14.1s |
| `CAT20_U0_B274_PRE` (`20` `CAT43` `U_0` × `B274`) | 5,480 | 5,480 | 100.00% | 0 | 0 | 17.3s |
| **GRAND TOTAL** | **179,094** | **179,094** | **100.0000%** | **0** | **0** | **540.4s** |

## Interpretation & Limits
- **100.0000% exact exclusion (`0` `SAT`, `0` `CAP`)** across every exact zero-repeat non-rotation `AGL(1, 83)` and cut-shifted `CAT43` ordinary letter shuffle `U_0` in the tested scopes — including the entire **Dual Shuffle-on-Letter + Cut-on-Space** (`U_0` = cut-shifted `CAT43`, `U_sp = R^k`) and **Double-Shuffle `CAT43`** families in Plain, `PRE-STEP`, and `ZFREE`.
- **Reopen condition:** Non-`CAT43` `U_0`s (next sweep: `NONCAT237 + 4,978` 2D-Grid/Feistel/DLog/Physical), `K != 27`, `OMIT_PREV`, or arbitrary unstructured `(U_0, U_sp)`.
- **Script:** `scratch/r3_nonrot_letter_shuffle_u0_agl83_and_cat43_2c.py`.
