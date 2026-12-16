# N1499 — Double-Space Core 2-Class XGAK (`no_adj = False`, All 43 Catalog B × All 82 Strides)

## Summary
Directly tested the user's double-space hypothesis (motivated by the double space in the Noita Game Lore wiki secret-messages text, where a colon became a space) against the flagship 2-Class XGAK model (`{letter -> R^s, space -> B}`, arbitrary `P_0 in S_83`, all `43` catalog `B`, all `82` strides `s in 1..82`, `max_wlen = 12`, `use_e1 = True`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6`, `node_cap = 300,000`) with **`no_adj = False`** (adjacent spaces allowed everywhere in `privW`, `privE`, `H5`, `gapW`, `gapE`). Every prior core catalog sweep enforced `no_adj = True`.
Corpus: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).

## Mandatory Planted Calibrations (With Real Double Spaces)
| Calibration (Planted Arbitrary `P_0` + Double Spaces) | `no_adj = False` | `no_adj = True` Control |
| --- | --- | --- |
| `Plain K=27, s=40, MONGEAN_0` | **`status = 1`** (`3,356` nodes) | `status = 0` (missed!) |
| `Plain K=37, s=31, FARO_OUT` | **`status = 1`** (`24,860` nodes) | `status = 0` (missed!) |
| `OMIT_PREV K=27, s=12, MILK_FWD` | **`status = 1`** (`665` nodes) | `status = 0` (missed!) |

This proves `no_adj = True` genuinely would have missed a double-space plaintext under all three profiles, and `no_adj = False` recovers all three cleanly.

## Results
| Slice | Rules | `NO` (Exact) | `SAT` | `CAP` (`300k`) | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `DS_PLAIN_K27` (`43 B × 82 s`, `no_adj=False`) | `3,526` | **`3,526` (`100.00%`)** | **`0`** | **`0`** | `24.3s` |
| `DS_PLAIN_K37` (`43 B × 82 s`, `no_adj=False`) | `3,526` | **`3,524` (`99.94%`)** | **`0`** | `2` (`s=1,2`) | `21.8s` |
| `DS_OMIT_K27` (`43 B × 82 s`, `no_adj=False`) | `3,526` | **`3,488` (`98.92%`)** | **`0`** | `38` (`s<=5`) | `70.8s` |
| **Total (`N1499`)** | **`10,578`** | **`10,538` (`99.62%`)** | **`0`** | **`40`** | **`116.9s`** |

## Exact Scope & Conclusion
- **Exact Exclusion:** `Plain K=27` flagship 2-Class XGAK with double spaces allowed (`no_adj = False`, `max_wlen = 12`) is **100.00% refuted (`3,526/3,526 NO, 0 CAP`)** across all `43` catalog `B` and all `82` strides for arbitrary `P_0 in S_83`.
- For `Plain K=37` (`3,524/3,526 NO`) and `OMIT_PREV K=27` (`3,488/3,526 NO`), **100% of viable `lag=1` strides** are refuted (`0 SAT`); all `40` `CAP` rules lie at small `s <= 5` (`REV_HALF1`, `REV_BOTH_HALF`, `FARO`, `MILK`, `PILES`) and remain `UNKNOWN`, not excluded.
- Script: `scratch/r3_double_space_core.py`.
