# N1505 — 2-Phase Alternating-Space-Shuffle XGAK (B_even / B_odd, 15,312 Arbitrary-P_0 Rules)

## Summary
Tested 2-Phase Alternating-Space-Shuffle XGAK (`letter -> R^s`, even space -> `B_0`, odd space -> `B_1`, arbitrary `P_0 in S_83`, BOTH initial space parities `par0 in {0, 1}`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6 + W1[63:93)` with exact parity-sync enforcement, `no_adj = True`, `max_wlen = 12`, `cap = 150,000`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. **`ALT_FLAG240_PLAIN_26S` (`6,240` rules):** All `16 × 15 = 240` ordered flagship pairs `(B_0 != B_1)` × all `26` Plain `K=27` strides `s in [29..54]` (`N1338` -> implies all `82` strides!).
2. **`ALT_FLAG240_OMIT_22S` (`5,280` rules):** Same `240` ordered pairs on `OMIT_PREV K=27` × `22` viable strides (`9..19, 64..74`).
3. **`ALT_43_INV_SQ_PLAIN` (`2,054` rules) & `ALT_43_INV_SQ_OMIT` (`1,738` rules):** All `43` catalog `(B, B^{-1})` and `(B, B^2)` non-trivial alternating pairs on Plain `K=27` (`26` strides) and `OMIT_PREV K=27` (`22` strides).

## Mandatory Planted Calibrations (Arbitrary `P_0`)
- `PLAIN_M0_FO` (`MONGEAN_0 / FARO_OUT, s = 35`): **`status = 1`**.
- `OMIT_FO_FI` (`FARO_OUT / FARO_IN, s = 14, OMIT_PREV`): **`status = 1`**.

## Results
| Slice | Rules | `NO` (Exact) | `SAT` | `CAP` | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ALT_FLAG240_PLAIN_26S` | `6,240` | **`6,240` (`100.00%`)** | **`0`** | **`0`** | `26.1s` |
| `ALT_FLAG240_OMIT_22S` | `5,280` | **`5,280` (`100.00%`)** | **`0`** | **`0`** | `2.3s` |
| `ALT_43_INV_SQ_PLAIN` | `2,054` | **`2,054` (`100.00%`)** | **`0`** | **`0`** | `0.8s` |
| `ALT_43_INV_SQ_OMIT` | `1,738` | **`1,738` (`100.00%`)** | **`0`** | **`0`** | `0.9s` |
| **Total (`N1505`)** | **`15,312`** | **`15,312` (`100.00%`)** | **`0`** | **`0`** | **`30.2s`** |

## Exact Scope & Conclusion
- **100.00% complete exact exclusion (`0 CAP, 0 SAT`)** of all `15,312` arbitrary-`P_0` 2-Phase Alternating-Space-Shuffle rules (both `par0 in {0, 1}`, `K = 27`, `no_adj = True`, `max_wlen = 12`).
- Script: `scratch/r3_alternating_space_shuffles.py`.
