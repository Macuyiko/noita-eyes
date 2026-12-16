# N1542: Completing All `16/16` Flagship `B`s on Unbracketed `3-Class VOWELS_5` (`cap=4M`, Zero `d=0,3,8` Space Pinning)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27` commuting `3-Class VOWELS_5` (`U_c=R^{s0}, U_v=R^{s1}, U_sp=B`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), **ZERO `d=0,3,8` space pinning**, `vr<=3, cr<=5, max_wlen=12`, full 83-entry dedup, `node_cap=4,000,000`:
  - Remaining `12` `FLAGSHIP16` `B`s (`MONGEAN_1, FARO_OUT_INV, FARO_IN, FARO_IN_INV, MILK_FWD, MILK_INV, REV_HALF0, REV_BOTH_HALF, PILES_2_REV, PILES_4_FWD, MUL_5, JOSEPHUS_2`) x `6` natural `(s0,s1)` relations x `28` base strides (`[29..54] U {27, 56}`) = **`2,016` rules** (`611.7s`).
  - Combined with `N1537`'s `TOP4` (`625/672 = 93.01%`), completes **ALL `16/16` `FLAGSHIP16` `B`s (`2,688` rules) UNBRACKETED at `cap=4M` -> `2,406/2,688 (89.51%)` exact `NO`, `0` SAT, `282` CAP** (up from `18.91%` in `N1530`).

## Mandatory Dual Planted Arbitrary-$P_0$ Calibration
- `CALIB UNBRACK V5 REV` (with **letters** at `d=0, 3, 8`): **`unbrack=1, brack_ctrl=0`** (PASS)

## Results
| Flagship `B` | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `MONGEAN_1` | 168 | 144 (85.71%) | 0 | 24 | 102.7s |
| `FARO_OUT_INV` | 168 | 167 (99.40%) | 0 | 1 | 44.1s |
| `FARO_IN` | 168 | 140 (83.33%) | 0 | 28 | 56.7s |
| `FARO_IN_INV` | 168 | 133 (79.17%) | 0 | 35 | 50.4s |
| `MILK_FWD` | 168 | 156 (92.86%) | 0 | 12 | 45.3s |
| `MILK_INV` | 168 | 147 (87.50%) | 0 | 21 | 47.4s |
| `REV_HALF0` | 168 | 168 (100.00%) | 0 | 0 | 36.0s |
| `REV_BOTH_HALF` | 168 | 168 (100.00%) | 0 | 0 | 9.4s |
| `PILES_2_REV` | 168 | 165 (98.21%) | 0 | 3 | 63.4s |
| `PILES_4_FWD` | 168 | 116 (69.05%) | 0 | 52 | 51.9s |
| `MUL_5` | 168 | 150 (89.29%) | 0 | 18 | 48.7s |
| `JOSEPHUS_2` | 168 | 127 (75.60%) | 0 | 41 | 55.7s |
| **Total (`N1542`)** | **2,016** | **1,781 (88.34%)** | **0** | **235** | **611.7s** |
| *Combined `FLAGSHIP16` (`N1537`+`N1542`)* | *2,688* | *2,406 (89.51%)* | *0* | *282* | — |

## Scope Boundaries / Revisit Conditions
- `235` `CAP` rules (`282` across all `16` flagship `B`s) remain `UNKNOWN` (not excluded).
- Non-flagship `B`s, uncoupled `(s0,s1)`, `OMIT_PREV`, and strides outside `[29..54] U {27,56}` remain outside scope.
