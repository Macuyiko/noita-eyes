# First-Ever Non-Cyclic Letter-Move `U_0` `2-Class` XGAK (`Two-Gear`, `Swap o R^s`, `Slide o R^s`, `RevBlock o R^s`, Zero-Repeat `B_1 o R^s`) & Non-Commuting Affine `3-Class` (`81` Slopes) Closure (`N1747`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `no_adj=True`, `max_wlen=12`.
  - **Part 1 — Non-Cyclic Letter-Move $U_0 \in S_{83}$ (`K=27`, NOT conjugate to any 83-cycle; all $U_0$ strictly zero-repeat $U_0([0..26]) \cap [0..26] = \emptyset$, `cap=150k`):**
    - `TWOGEAR_1056U_CAT43`: Two independent disjoint rotating gears of sizes $L_1 + L_2 = 83$ ($L_1 \in [54..81]$, `1,056` zero-repeat `(L1, s1, s2)` pairs $\times$ ALL `43` catalog `B`s = `45,408` rules).
    - `SWAP_ROT_U0_TOP8`: $U_0 = \text{swap}(a, b) \circ R^s$ (splits the 83-cycle into two disjoint cycles; all `1,540` reserve swaps $a < b \in [27..82]$ $\times$ `10` core strides $\times$ `TOP8` `B` = `123,200` rules).
    - `SLIDE_ROT_U0_TOP8`: $U_0 = \text{slide}(a \to b) \circ R^s$ (all `3,080` reserve slides $a \neq b \in [27..82]$ $\times$ `6` core strides $\times$ `TOP8` `B` = `147,840` rules).
    - `REVBLK_ROT_U0_CAT43`: $U_0 = \text{rev\_block}(a, L) \circ R^s$ ($L \in \{3,4,5,8,12,16,27,41,56\}$, `1,470` unique zero-repeat $U_0$ $\times$ ALL `43` catalog `B`s = `63,210` rules).
    - `ZR_B1_ROT_U0_CAT43`: ALL `1,668` unique zero-repeat $U_0 = B_1 \circ R^s$ or $R^s \circ B_1$ discovered across all `280` `CAT43 + NONCAT237` $B_1$'s $\times$ ALL `43` catalog $B_2$'s = `71,724` rules.
  - **Part 2 — First-Ever Non-Commuting Affine `3-Class` ($U_0 = R^s$, $U_1(x) = ax + b \bmod 83$, $U_{\text{sp}} = B$; `MAX_AE=16,384`, `cap=1.5M`):**
    - All `81` non-trivial slopes $a \in [2..82]$ ($b=0$) plus the involution $(-x+1) \bmod 83$ (`82` total $U_1$) $\times$ `4` core strides $\times$ `TOP4` (`FARO_OUT`, `MONGEAN_0`, `REV`, `PILES_5_FWD`) on `V5` (`K=27`, `1,312` rules) and `PUNCT4` (`K=31`, `1,312` rules).

## Calibration (Recovery Check)
3/3 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 TWOGEAR (60,30,7)`: `status=1`
- `CALIB2 SWAP_ROT(30,55)oR28`: `status=1`
- `CALIB3 NCAFF3C V5 (R35,2x)`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `TWOGEAR_1056U_CAT43` | 45,408 | 45,408 | **100.00%** | 0 | 0 | 124.8s |
| `SWAP_ROT_U0_TOP8` | 123,200 | 123,200 | **100.00%** | 0 | 0 | 195.2s |
| `SLIDE_ROT_U0_TOP8` | 147,840 | 147,840 | **100.00%** | 0 | 0 | 237.1s |
| `REVBLK_ROT_U0_CAT43` | 63,210 | 63,210 | **100.00%** | 0 | 0 | 128.3s |
| `ZR_B1_ROT_U0_CAT43` | 71,724 | 71,724 | **100.00%** | 0 | 0 | 170.2s |
| `NCAFF3C_V5_TOP4_1.5M` | 1,312 | 1,312 | **100.00%** | 0 | 0 | 250.2s |
| `NCAFF3C_P4_TOP4_1.5M` | 1,312 | 1,312 | **100.00%** | 0 | 0 | 92.8s |
| **Grand Total** | **454,006** | **454,006** | **100.0000%** | **0** | **0** | **1,198.6s** |

## Scope & Limitations
- Excludes all `454,006/454,006 (100.0000%)` tested non-cyclic letter-move `U_0` `2-Class` rules and non-commuting affine `3-Class` (`V5` & `PUNCT4`) rules under Cluster-1 (`no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$) with `0` CAP.
- Arbitrary unstructured non-cyclic `U_0`, non-zero affine shifts $b \neq 0$ in `NCAFF3C`, `K!=27/31`, and arbitrary unstructured `B` remain open.
