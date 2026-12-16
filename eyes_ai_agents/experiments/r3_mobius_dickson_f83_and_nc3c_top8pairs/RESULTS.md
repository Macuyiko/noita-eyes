# Möbius/PGL(2, 83) Fractional-Linear & Dickson Permutation-Polynomial Space Shuffles (`F_83`) + Non-Commuting `3-Class` `TOP8 x TOP7` Closure (`N1744`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `no_adj=True`, `max_wlen=12`.
  - **Part 1 (2-Class `PGL(2, 83)` Möbius Involution-Completed Bijections, `K=27` Plain, all `32` zero-repeat strides `s in [27..58]`, `cap=150k`):**
    - `MOBIUS_INV_6806_K27`: All `6,806` non-affine fractional-linear bijections $f_{a,b,d}(x) = a/(x+d) + b \pmod{83}$ with $f(-d) = b$ (swapping $\infty \leftrightarrow b$ across all $a \in \mathbb{F}_{83}^*, d \in \mathbb{F}_{83}$, `b=0` normalized by shift symmetry -> `6,806` unique bijections) $\times 32$ strides = `217,792` rules.
    - `MOBIUS_D0_6806_K27`: All `6,806` pole-at-zero Mobius completions $f(x) = a/(x+d) \pmod{83}$ with $f(-d) = 0$ (alternative completion) $\times 32$ strides = `217,792` rules.
  - **Part 2 (2-Class Dickson Permutation Polynomials over $\mathbb{F}_{83}$, `K=27` Plain & `PRE-STEP`, all `32` zero-repeat strides, `cap=150k`):**
    - All `21` odd degrees $e \in [3..81]$ strictly coprime to $83^2 - 1 = 6,888$ ($\gcd(e, 6888) = 1$, verified exact bijections on $\mathbb{F}_{83}$), across all $a \in \mathbb{F}_{83}$ (`a=0` gives monomial power perms, `a!=0` gives non-monomial Dickson polynomials $D_e(x, a)$), both Pull & Scatter (inverse) directions -> `3,394` unique verified Dickson bijections $\times 32$ strides = `108,608` Plain + `108,608` `PRE-STEP`.
  - **Part 3 (E1-Anagram-Sound `3-Class V5` on `200` Representative Möbius + Dickson `B`s, `6` rels $\times 10$ core strides, `cap=300k`):** `12,000` rules.
  - **Part 4 (Non-Commuting `3-Class` `U_0 = R^s, U_1 = B_1, U_{sp} = B_2` across ALL `56 = 8 x 7` Ordered Distinct `TOP8` Pairs, `10` core strides, `cap=1.5M`, `MAX_AE = 16,384`):**
    - `NC3C_TOP8x7_V5_1.5M` (`K=27`, `V5` vowels, `560` rules) and `NC3C_TOP8x7_P4_1.5M` (`K=31`, `PUNCT4` rare class, `560` rules).

## Calibration (Recovery Check)
3/3 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 MOBIUS 7/(x+13) PL`: `status=1`
- `CALIB2 DICKSON D5(x,3) PRE`: `status=1`
- `CALIB3 NC3C V5 (R35, FO, M0)`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `MOBIUS_INV_6806_K27` | 217,792 | 217,792 | **100.00%** | 0 | 0 | 601.2s |
| `MOBIUS_D0_6806_K27` | 217,792 | 217,792 | **100.00%** | 0 | 0 | 571.0s |
| `DICKSON_F83_K27_PLAIN` | 108,608 | 108,608 | **100.00%** | 0 | 0 | 248.2s |
| `DICKSON_F83_K27_PRE` | 108,608 | 108,608 | **100.00%** | 0 | 0 | 280.5s |
| `MOBIUS_DICKSON_3C_V5` | 12,000 | 10,146 | 84.55% | 0 | 1,854 | 376.8s |
| `NC3C_TOP8x7_V5_1.5M` | 560 | 560 | **100.00%** | 0 | 0 | 134.9s |
| `NC3C_TOP8x7_P4_1.5M` | 560 | 560 | **100.00%** | 0 | 0 | 57.2s |
| **Grand Total** | **665,920** | **664,066** | **99.7216%** | **0** | **1,854** | **2,301.8s** |

## Scope & Limitations
- Excludes all tested `PGL(2, 83)` Möbius completions (`13,612` unique `B`s), all `3,394` verified Dickson permutation polynomials over $\mathbb{F}_{83}$ (Plain & `PRE-STEP`), and all `56` ordered distinct `TOP8` pairs in Non-Commuting `3-Class` (`V5` & `PUNCT4`) under Cluster-1 (`K=27`/`K=31`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$).
- `1,854` CAPs in `MOBIUS_DICKSON_3C_V5` remain strictly `UNKNOWN`. Higher-degree non-Dickson permutation polynomials over $\mathbb{F}_{83}$, `K!=27`, unbracketed `3-Class`, and arbitrary unstructured `B` remain open.
