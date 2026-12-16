# N1506 — External / Non-Adjacent Space Slot 2-Class XGAK (All 57 j_sp in [26..82], Plain, Double-Space, & OMIT_PREV = 128,558 Arbitrary-P_0 Rules)

## Summary
Tested 2-Class XGAK where the `26` letters occupy `[0..25]` (step `R^s`) and the single space slot sits at an **external non-adjacent index `j_sp in [26..82]`** (step `B`), covering natural non-contiguous layouts such as `j_sp = 36` (`a-z + 0-9 + sp`), `j_sp = 62` (`a-z + A-Z + 0-9 + sp`), `j_sp = 32` (ASCII space), `j_sp = 41` (deck midpoint), and `j_sp = 82` (bottom of deck), for arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + W1[63:93)`), `max_wlen = 12`, `cap = 150,000`, on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. **`EXT_JSP_PLAIN_ALL26S` (`63,726` rules):** All `57` `j_sp in [26..82]` × all `43` catalog `B` × all `26` mathematically possible Plain strides `s in [29..54]` (`N1338` letter-only `lag=2` bound -> implies all `82` strides!).
2. **`EXT_JSP_DS_TOP8_26S` (`11,856` rules):** All `57` `j_sp in [26..82]` × `TOP8` flagship `B` × `26` strides with **double spaces allowed (`no_adj = False`)**.
3. **`EXT_JSP_OMIT_22S` (`52,976` rules):** All `56` `j_sp in [26..81]` × all `43` catalog `B` × `22` viable `OMIT_PREV` strides (`9..19, 64..74`).

## Mandatory Planted Calibrations (Arbitrary `P_0`)
- `PLAIN_j82` (`j_sp = 82, s = 35, MONGEAN_0, no_adj = True`): **`status = 1`**.
- `DS_j62` (`j_sp = 62, s = 40, FARO_OUT, no_adj = False`, double spaces inside `H5`): **`status = 1`**.
- `OMIT_j36` (`j_sp = 36, s = 14, MILK_FWD, OMIT_PREV`): **`status = 1`**.

## Results
| Slice | Rules | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `EXT_JSP_PLAIN_ALL26S` | `63,726` | **`63,726` (`100.0000%`)** | **`0`** | **`0`** | `41.6s` |
| `EXT_JSP_DS_TOP8_26S` | `11,856` | **`11,856` (`100.0000%`)** | **`0`** | **`0`** | `11.4s` |
| `EXT_JSP_OMIT_22S` | `52,976` | **`52,976` (`100.0000%`)** | **`0`** | **`0`** | `19.2s` |
| **Total (`N1506`)** | **`128,558`** | **`128,558` (`100.0000%`)** | **`0`** | **`0`** | **`72.3s`** |

## Exact Scope & Conclusion
- **100.0000% complete exact exclusion (`0 CAP, 0 SAT`)** of all `128,558` arbitrary-`P_0` External Space Slot rules (`j_sp in [26..82]`; and across all `82` strides for `Plain K=27, no_adj=True` via `N1338`).
- Script: `scratch/r3_external_space_slot_jsp.py`.
