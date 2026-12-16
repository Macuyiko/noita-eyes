# N1508 — 3-Class Sparse-Punctuation XGAK (`{Letters -> R^s, Space -> B, Punct -> id / U_p}`, 7,202 Arbitrary-P_0 Rules)

## Summary
Tested 0%-tested 3-Class Sparse-Punctuation XGAK (where letters `[1..26]` step `R^s`, space `{0}` steps `B`, and punctuation `[27..27+m-1]` steps `U_punct`, with iterative deepening over total punctuation count `<= 3` across `privE + H5 + gapW`, `<= 1` in `gapE`, arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver `H5 + W1S + H1 + H6 + W1[63:93)`, `no_adj_sp = True`, `max_wlen = 12`, `cap = 150,000`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
1. **`U_punct = id (R^0)`** ("punctuation emits `P[p]` with NO deck step"): `m in {1, 4, 6, 10}` punctuation slots × all `43` catalog `B` × all `26` Plain `K=27` strides `s in [29..54]` (`4,472` rules).
2. **`7` non-trivial `U_punct`** (`R^1`, `R^{-s}`, `B^{-1}`, `B^2`, `REV`, `FARO_OUT`, `MONGEAN_0`): `m = 6` punctuation slots × `FLAG16` flagship `B` × `26` strides (`2,730` distinct non-degenerate rules).

## Mandatory Planted Calibrations (Arbitrary `P_0`, With Real Punctuation in `privE`, `H5`, `gapE`)
- `PUNCT_ID_m6` (`s = 35, MONGEAN_0, U_punct = id`): **`status = 1`** (`25.43s` incl. JIT).
- `PUNCT_REV_m6` (`s = 40, FARO_OUT, U_punct = REV`): **`status = 1`** (`0.15s`).

## Results
| Slice | Rules | `NO` (Exact) | `SAT` | `CAP` (`150k`) | Runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| `PUNCT_ID_m01_43B_26S` (`U_punct = id`, `1` slot) | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `34.7s` |
| `PUNCT_ID_m04_43B_26S` (`U_punct = id`, `4` slots) | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `13.1s` |
| `PUNCT_ID_m06_43B_26S` (`U_punct = id`, `6` slots) | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `19.2s` |
| `PUNCT_ID_m10_43B_26S` (`U_punct = id`, `10` slots) | `1,118` | **`1,118` (`100.00%`)** | **`0`** | **`0`** | `20.4s` |
| `PUNCT_7UP_m06_F16_26S` (`7` `U_punct`, `6` slots) | `2,730` | **`2,240` (`82.05%`)** | **`0`** | `490` | `64.2s` |
| **Total (`N1508`)** | **`7,202`** | **`6,712` (`93.20%`)** | **`0`** | **`490`** | **`151.6s`** |

## Exact Scope & Conclusion
- **100.00% complete exact exclusion (`0 CAP, 0 SAT`)** of `U_punct = id` ("punctuation does not step the deck") across all `m in {1, 4, 6, 10}`, all `43` catalog `B`, and all `26` Plain strides `s in [29..54]` (within `<= 2` punctuation chars in `H5+gapW`, `<= 1` in `privE`, `<= 1` in `gapE`).
- Across the `7` non-trivial `U_punct` choices (`FLAG16`, `m = 6`), **`2,240/2,730` (`82.05%`) are strictly refuted (`NO`)** and **`0` return `SAT`**; the `490` `CAP` rules remain `UNKNOWN`.
- Script: `scratch/r3_3class_punct_rare_trigger.py`.
