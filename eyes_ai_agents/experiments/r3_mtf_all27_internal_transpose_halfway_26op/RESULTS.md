# Experiment `r3_mtf_all27_internal_transpose_halfway_26op` (`N1784`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Complete All-27 Internal `Move-to-Slot(p -> Y) o R^s` closure (completing ALL `83 / 83` single-target `Move-to-Slot` operators alongside `N1775`'s `56` reserve slots `X in [27..82]`), deep `Move-to-Front` (`MTF`, `Y=0`) closure, and two brand-new self-organizing `26`-op physical deck heuristics (`Transpose-Left Swap(p, p-1) o R^s` and `Move-Halfway (p -> p // 2) o R^s`), all preserving reserve slots `[27..82]` unblurred.
- **Solver:** Shared-`P_0` coupled `W1[1:96) + E2[1:106)` deterministic-replay solver (`W1[1:25) == E2[1:25)` exact shared `P_25`, lockstep `H5` + deterministic `W1S` + deterministic `H6 + H1` bijection intersection, `ex_emit` cross-narrowing, iterative `prop_singletons`, backtrack-safe `intersect_rhs`), arbitrary `P_0 in S_83`, `K=27`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions, `cap=500k` (`cap=3M` on `MTF_Y0_30S_NA26_3M`).
- **Calibrations (`4/4` direct planted arbitrary-$P_0$ PASS):**
  - `CALIB1 MOVE_Y13_S28_M0` (`Move-to-Internal Y=13 o R^28`, `MONGEAN_0`) -> `status=1`
  - `CALIB2 MOVE_Y26_S35_MK` (`Move-to-Internal Y=26 o R^35`, `MILK_FWD`) -> `status=1`
  - `CALIB3 TRANS_S30_M0` (`Transpose-Left Swap(p, p-1) o R^30`, `MONGEAN_0`) -> `status=1`
  - `CALIB4 HALFWAY_S41_MK` (`Move-Halfway p -> p//2 o R^41`, `MILK_FWD`) -> `status=1`

## Results (`342.9s` total)
| Block | Rules | Exact `NO` | `% NO` | Coarse `cSAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `MTY_ALL27_10S_NA26` (ALL `27` `Y in [0..26]` × `10s` × `NA26`) | 7,020 | 4,913 | 69.99% | **0** | 2,107 | 158.4s |
| `MTY_5Y_5S_NEW80` (`Y in {0,6,13,20,26}` × `5s` × `NEW80`) | 2,000 | 1,514 | 75.70% | **0** | 486 | 21.8s |
| `MTF_Y0_30S_NA26_3M` (`Y=0` × ALL `30` zr `s` × `NA26`, `cap=3M`) | 780 | 756 | **96.92%** | **0** | 24 | 36.2s |
| `MTF_Y0_5S_NC194` (`Y=0` × `5s` × `194` `NC194`) | 970 | 447 | 46.08% | **0** | 523 | 16.9s |
| `TRANS_30S_NA26` (`Swap(p, p-1)` × `30s` × `NA26`) | 780 | 4 | 0.51% | 709 | 67 | 4.0s |
| `TRANS_10S_NEW80` (`Swap(p, p-1)` × `10s` × `NEW80`) | 800 | 29 | 3.62% | 512 | 259 | 13.7s |
| `TRANS_5S_NC194` (`Swap(p, p-1)` × `5s` × `NC194`) | 970 | 22 | 2.27% | 863 | 85 | 9.5s |
| `HALFWAY_30S_NA26` (`p -> p//2` × `30s` × `NA26`) | 780 | 26 | 3.33% | 668 | 86 | 5.6s |
| `HALFWAY_10S_NEW80` (`p -> p//2` × `10s` × `NEW80`) | 800 | 117 | 14.62% | 491 | 192 | 10.7s |
| **GRAND TOTAL** | **14,900** | **7,828** | **52.54%** | **3,243** | **3,829** | **342.9s** |

## Interpretation & Limits
- **All-27 Internal `Move-to-Slot(p -> Y)` (`7,630 / 10,770 = 70.84%` exact `NO`, `0` `cSAT`):** Zero survivors across all `27` internal target slots `Y in [0..26]`, with `Move-to-Front` (`Y=0`) reaching **`756 / 780` (`96.92%`) exact `NO`, `0` `cSAT`** across all `30` zero-repeat strides on `NA26` at `cap=3M`. Combined with `N1775`, all `83 / 83` single-target `Move-to-Slot(p -> Y)` operators are now covered.
- **`Transpose-Left` & `Move-Halfway`:** Because the emitted card `c_t` itself lands at a `p`-dependent slot (`p-1` or `p//2`), its post-step domain smears across `[0..25]` / `[0..13]` rather than pinning to a single slot `Y`, producing `3,243` coarse 1-card `cSAT` over-approximation leaks (NOT full-$p_t$ witnesses).
- **Script:** `scratch/r3_mtf_all27_internal_transpose_halfway_26op.py`.
