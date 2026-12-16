# N1507 — Alignment-Free, P_0-Independent Exclusion of Petri D3-S Relative Single-Card Slide (`pop(p) -> (p+d)%83 o R^s`, K = 27, 37, 42, 52)

## Summary
Tested two 0%-tested relative single-card slide mechanisms (`D3-S`, Solitaire / `VectorRemove+insert` by relative offset `d in [2..81]` — `d = 1` is `D3-C swap(p, p+1)` already 100% refuted in `N1340` — followed by cyclic rotation `R^s` for all `s in [0..82]`, arbitrary `P_0 in S_83`, using all 9 panels `[1:]` + corpus prefix/isomorph ties, exact Stage-1 1-card forward-backward propagation + singleton elimination + `83`-bipartite matching) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
- **`CIRC_SLIDE`:** Circular deck slide (Solitaire-style): card at `p` moves to `q = (p + d) % 83`, cards in cyclic arc `(p, q]` shift by `-1`, then `R^s`.
- **`LIN_SLIDE`:** Linear `list.pop(p); list.insert((p + d) % 83, v)` (`poro` `VectorRemove` + `insert`), then `R^s`.

## Mandatory Planted Calibrations (Arbitrary `P_0`, Full 9-Panel Corpus Ties)
- `CIRC_SLIDE (d = 2, s = 14, K = 27)`: Stage 1 survives (`status = 2`), opening-first MRV-DFS recovers **`status = 1`**.
- `LIN_SLIDE (d = 17, s = 35, K = 27)`: Stage 1 survives (`status = 2`), MRV-DFS survives (`status = 2 != 0`).

## Results (`6,640` `(d, s)` Pairs Per Variant × `K`)
| `K` | Variant | Pairs | Stage-1 `NO` (Exact) | Stage-1 Survivors (`UNKNOWN`) | Runtime |
| ---: | --- | ---: | ---: | ---: | ---: |
| `27` | `CIRC_SLIDE` | `6,640` | **`6,640` (`100.00%`)** | **`0`** | `4.6s` |
| `27` | `LIN_SLIDE` | `6,640` | **`6,640` (`100.00%`)** | **`0`** | `1.2s` |
| `37` | `CIRC_SLIDE` | `6,640` | **`6,640` (`100.00%`)** | **`0`** | `7.3s` |
| `37` | `LIN_SLIDE` | `6,640` | **`6,640` (`100.00%`)** | **`0`** | `3.1s` |
| `42` | `CIRC_SLIDE` | `6,640` | **`6,640` (`100.00%`)** | **`0`** | `2.3s` |
| `42` | `LIN_SLIDE` | `6,640` | **`6,633` (`99.89%`)** | `7` | `5.6s` |
| `52` | `CIRC_SLIDE` | `6,640` | **`6,347` (`95.59%`)** | `293` | `36.3s` |
| `52` | `LIN_SLIDE` | `6,640` | **`2,692` (`40.54%`)** | `3,948` | `109.4s` |
| **Total** | **Both `D3-S` variants (`K = 27..52`)** | **`53,120`** | **`48,872` (`92.00%`)** | **`4,248`** | **`169.8s`** |

## Exact Scope & Conclusion
- **100.00% alignment-free, `P_0`-independent exact exclusion (`0` survivors)** of both circular and linear `D3-S` relative single-card slides (`d in [2..81], s in [0..82]`) for all `K <= 37`, and of circular `D3-S` for all `K <= 42`.
- Combined with `N1336`, `N1340`, and `N1341`, ALL four major single-card `D3` local-move families (`D3-A` fixed swap, `D3-B` fixed pop-insert incl. MTF/MTB, `D3-C` relative swap, `D3-S` relative slide) are now **100.00% refuted at `K = 27` for arbitrary `P_0 in S_83`**.
- Stage-1 survivors at `K = 42` (`7` `LIN_SLIDE`) and `K = 52` (`4,241`) remain `UNKNOWN`, not excluded.
- Script: `scratch/r3_d3s_relative_slide_mrv.py`.
