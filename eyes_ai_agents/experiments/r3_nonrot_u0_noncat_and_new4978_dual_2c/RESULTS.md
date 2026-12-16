# Experiment `r3_nonrot_u0_noncat_and_new4978_dual_2c` (`N1783`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Massive non-affine extension of `N1779` — **Non-Rotation Ordinary Letter Shuffles `U_0`** (`U_0([0..26]) cap [1..26] == empty`, excl. pure `R^s`, `AGL(1, 83)`, and all `CAT43` cut-shifts) harvested from ALL `237` `NONCAT237` + ALL `~4,978` `2D-Grid / Feistel-XOR-LFSR / DLog-Exp-QR / Physical-Card` shuffles (`3,649` strictly new zero-repeat non-affine `U_0`s discovered: `NONCAT=184, 2DGRID=1,198, FEISTEL=380, DLOG=114, PHYS=1,773`; `848` maximally diverse `U_0`s selected: `NC=184, G2D=200, FEI=150, DLG=114, PHY=200`).
  - Paired with:
    1. **Exact Dual of Standard 2-Class (`Shuffle-on-Letter U_0 + Pure Cut-on-Space R^k`):** ALL `82` nonzero cuts `R^1..R^82` (Plain & `PRE-STEP`, plus `21`-cut `ZFREE` on `200` diverse `U_0`s).
    2. **Double-Shuffle Non-Affine (`U_0` × ALL `26` `NA26` non-affine `CAT43` Space shuffles):** Plain & `PRE-STEP`.
- **Solver:** Exact Cluster-1 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`, `K=27`, zero `d=0,3,8` pinning, `cap=200k` (`no_adj=True, max_wlen=12` for Plain/`PRE-STEP`; `no_adj=False, max_wlen=99, max_adj=3` for `ZFREE`).
- **Calibrations (`3/3` direct planted arbitrary-$P_0$ PASS):**
  - `CALIB1 NONCAT_U0 + R19 PL` -> `status=1`
  - `CALIB2 GRID_U0 + R41 PRE` -> `status=1`
  - `CALIB3 PHYS_U0 + M0 PL` -> `status=1`

## Results (`518.3s` total)
| Block | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `NEW_U0_DUAL_R82_PLAIN` (`848` `U_0` × `82` cuts `R^k`) | 69,536 | 69,536 | 100.00% | 0 | 0 | 147.0s |
| `NEW_U0_DUAL_R82_PRE` (`848` `U_0` × `82` cuts `R^k`) | 69,536 | 69,536 | 100.00% | 0 | 0 | 218.9s |
| `NEW_U0_NA26_B_PLAIN` (`848` `U_0` × `26` `NA26`) | 22,048 | 22,048 | 100.00% | 0 | 0 | 49.8s |
| `NEW_U0_NA26_B_PRE` (`848` `U_0` × `26` `NA26`) | 22,048 | 22,048 | 100.00% | 0 | 0 | 50.4s |
| `NEW_U0_200_DUAL_R21_ZFR` (`200` `U_0` × `21` cuts `ZFREE`) | 4,200 | 4,200 | 100.00% | 0 | 0 | 34.4s |
| **GRAND TOTAL** | **187,368** | **187,368** | **100.0000%** | **0** | **0** | **518.3s** |

## Interpretation & Limits
- **100.0000% exact exclusion (`0` `SAT`, `0` `CAP`)** across all `187,368` newly tested non-affine `NONCAT237 / 2D-Grid / Feistel / DLog / Physical` ordinary letter-shuffle `U_0` rules (Dual Cut-on-Space Plain/`PRE-STEP`/`ZFREE` + Double-Shuffle `NA26` Plain/`PRE-STEP`).
- **Reopen condition:** Remaining `2,801` unsampled cut-shifts from the `3,649` harvested pool, `K != 27`, `OMIT_PREV`, or arbitrary unstructured `(U_0, U_sp)`.
- **Script:** `scratch/r3_nonrot_u0_noncat_and_new4978_dual_2c.py`.
