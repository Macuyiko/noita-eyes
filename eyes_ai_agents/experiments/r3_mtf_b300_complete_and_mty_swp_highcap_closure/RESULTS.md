# High-Cap Closure of Complete `B300` Move-to-Front (`MTF`), All-27 Internal `Move-to-Slot(p -> Y)`, & All-56 `Swap(p, X)` (`N1788`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` deterministic-replay solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5` + deterministic `W1S/H6/H1` bijection intersection + `ex_emit` + iterative `prop_singletons` + backtrack-safe `intersect_rhs`), `K=27`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions.
- **Calibration (`1/1` PASS):**
  - `CALIB1 MTF_Y0_S28_M0`: `status=1` (exact recovery of planted arbitrary-$P_0$ `Move-to-Front` cipher).
- **Script:** `scratch/r3_mtf_b300_25m_and_all27_mty_5m_swp_closure.py` (`803.8s` total wall time).

## Results

| Slice | Rules | Exact `NO` | `% NO` | CAPs Closed (vs `500k`) | `cSAT` | `REM_CAP` (`UNKNOWN`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `MTF_Y0_10S_NEW80_25M` (`NEW80 x 10s @25M`) | 800 | **800** | **100.00%** | `+212 / 212` | 0 | 0 | 144.9s |
| `MTF_Y0_5S_NC194_10M` (`NC194 x 5s @10M`) | 970 | **970** | **100.00%** | `+523 / 523` | 0 | 0 | 54.1s |
| `MTY_5Y_5S_NEW80_4M` (`NEW80 x 5Y x 5s @4M`) | 2,000 | **1,998** | **99.90%** | `+484 / 486` | 0 | 2 | 48.6s |
| `MTY_ALL27_10S_NA26_4M` (`NA26 x 27Y x 10s @4M`) | 7,020 | **6,962** | **99.17%** | `+2,049 / 2,107` | 0 | 58 | 206.6s |
| `SWP_ALL56_5S_NA26_5M` (`NA26 x 56X x 5s @5M`) | 7,280 | **7,113** | **97.71%** | `+554 / 721` | 0 | 167 | 199.6s |
| `SWP_10X_3S_NEW80_5M` (`NEW80 x 10X x 3s @5M`) | 2,400 | **2,343** | **97.62%** | `+214 / 271` | 0 | 57 | 41.8s |
| **Grand Total** | **20,470** | **20,186** | **98.6126%** | **`+4,036 / 4,320`** | **0** | **284** | **803.8s** |

## Conclusions (Model-Conditional)
1. **`100.0000%` Complete `B300` Move-to-Front (`MTF`, `Y=0`) Closure:** Combined with `N1787` (`780/780` `NA26` + `510` affine `N1759`), ALL `300/300` Space shuffles across `CAT43 + NC194 + NEW80` (`3,060 / 3,060` rules) under `MTF(p) o R^s` are exact `NO`, `0` cSAT, `0` CAP within the stated `K=27`, `no_adj=True`, `max_wlen=12` scope.
2. **All-27 Internal `Move-to-Slot(p -> Y)` & All-56 Reserve `Swap(p, X)`:** `99.17%` (`6,962/7,020`) of All-27 `NA26`, `99.90%` (`1,998/2,000`) of `NEW80` `MTY`, `97.71%` (`7,113/7,280`) of All-56 `NA26` `Swap`, and `97.62%` (`2,343/2,400`) of `NEW80` `Swap` are exact `NO` with `0` cSAT; the `284` remaining `CAP` entries are `UNKNOWN` (not exclusions).
