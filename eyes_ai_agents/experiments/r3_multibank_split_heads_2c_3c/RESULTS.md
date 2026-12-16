# First-Ever Multi-Bank / Split Read-Head Layouts (`H subset Z_83`) in `2-Class` & E1-Anagram-Sound `3-Class` XGAK (`N1745`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Non-contiguous multi-bank read-head layouts $H \subset \mathbb{Z}_{83}$ ($|H|=27$, Space $= 0$), enabling small exact zero-repeat strides $s \in [3..26]$ impossible on contiguous $[0..26]$. Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `no_adj=True`, `max_wlen=12`.
  - **10 Canonical Multi-Bank Layouts:**
    - `BANK2_HALF` (`[0..13) U [41..55)`, `30` zero-repeat strides, `min=14`), `BANK2_THIRD` (`[0..14) U [28..41)`, `4` strides), `BANK2_VOW_SP` (`[0..22) U [48..53)`, `10` strides, `min=22`), `BANK2_SP_SEP` (`{0} U [28..54)`, `4` strides, `min=26`), `BANK3_EVEN` (`9+9+9`, `30` strides, `min=9`), `BANK3_QWERTY` (`11+9+7`, `22` strides, `min=11`), `BANK4_EVEN` (`7+7+7+6`, `30` strides, `min=7`), `BANK5_EVEN` (`26` strides, `min=6`), `BANK6_EVEN` (`30` strides, `min=5`), `BANK9_TRIPLE` (`9x3`, `22` strides, `min=3`).
  - **Exhaustive 2-Bank Splits (`EXH_2BANK_225S_T8`):** All `225` distinct valid 2-bank splits $H = [0..a) \cup [b..b+27-a)$ across $a \in \{5, 9, 13, 18, 22\}$ and all $b$ admitting exact zero-repeat strides $\times$ `TOP8` `B`.
  - **Multi-Bank E1-Anagram-Sound `3-Class`:** `BANK2_VOW_SP` (`V5`), `BANK2_HALF` (`ALPH`), `BANK3_EVEN` (`V5`), `BANK4_EVEN` (`V5`) $\times$ `TOP8` `B` $\times$ `6` stride relations $\times$ all zero-repeat strides (`cap=400k`, bracketed `d=0,3,8`).

## Calibration (Recovery Check)
3/3 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 BANK3_EVEN s=10 PL`: `status=1`
- `CALIB2 BANK2_HALF s=15 PRE`: `status=1`
- `CALIB3 BANK2_VOW_SP 3C AN`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `MBANK10_CAT43_PLAIN` | 8,944 | 8,944 | **100.00%** | 0 | 0 | 43.7s |
| `MBANK10_CAT43_PRE` | 8,944 | 8,944 | **100.00%** | 0 | 0 | 45.1s |
| `MBANK10_NC237_PLAIN` | 49,296 | 49,296 | **100.00%** | 0 | 0 | 99.7s |
| `PRNG10_BANK2_HALF` | 98,910 | 98,910 | **100.00%** | 0 | 0 | 228.8s |
| `PRNG10_BANK3_EVEN` | 98,910 | 98,910 | **100.00%** | 0 | 0 | 247.4s |
| `PRNG10_BANK2_VOW_SP` | 32,970 | 32,970 | **100.00%** | 0 | 0 | 87.4s |
| `EXH_2BANK_225S_T8` | 23,600 | 23,600 | **100.00%** | 0 | 0 | 40.8s |
| `MBANK_3C_VOWSP_V5` | 480 | 480 | **100.00%** | 0 | 0 | 15.5s |
| `MBANK_3C_HALF_ALPH` | 1,440 | 1,323 | 91.88% | 0 | 117 | 70.8s |
| `MBANK_3C_BANK3_V5` | 1,440 | 1,429 | 99.24% | 0 | 11 | 68.7s |
| `MBANK_3C_BANK4_V5` | 1,440 | 1,414 | 98.19% | 0 | 26 | 56.5s |
| **Grand Total** | **326,374** | **326,220** | **99.9528%** | **0** | **154** | **1,062.7s** |

## Scope & Limitations
- Excludes all `321,574/321,574 (100.0000%)` tested `2-Class` multi-bank split read-head rules (`10` canonical layouts across `CAT43` Plain/`PRE-STEP`, `NONCAT237`, top-3 layouts across all `3,297` `PRNG10` `B`s, plus all `225` exhaustive 2-bank splits on `TOP8`) and `4,646/4,800 (96.79%)` E1-anagram-sound `3-Class` multi-bank rules under Cluster-1 (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$).
- `154` `3-Class` CAPs remain strictly `UNKNOWN`. Arbitrary unstructured `27`-subsets $H \subset \mathbb{Z}_{83}$, `K!=27`, unbracketed `3-Class`, and arbitrary unstructured `B` remain open.
