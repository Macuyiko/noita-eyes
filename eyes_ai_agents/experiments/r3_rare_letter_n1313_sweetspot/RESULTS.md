# `N1313` Sweet-Spot Sparse Rare-Letter & `Space + Rare-Letter` 2-Class XGAK Sweep (`50,912` Arbitrary-Deck Rules)

- **Ledger ID:** `N1321`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_rare_letter_n1313_sweetspot.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver `run_mt_batch` & exact `prev_c`-bounded `run_mt_omit_exact_batch`, full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` replay, `max_r1=2`, `300k` cap).

## Motivation & Model

Direct follow-up to the model-free dominant-class lower bound `N1313`, which proved that non-commuting `n`-Class XGAK requires dominant letter class weight $w_0 \ge 88\text{--}92\%$ (minor letter class $\le 8\text{--}12\%$) to survive the `19` corpus literal re-syncs. Closes `N1295`'s blind spot on that exact surviving sparse-letter regime across **all `43` catalog `B`**:
1. **Part 1 (Plain `K=27`, all `82` strides, `28,208` rules):** `8` natural sparse rare-letter and `space + rare-letter` clusters (`0.5%..9.6%` letter frequency): `RARE4_JQXZ`, `SP_RARE4`, `RARE6_KVJQXZ`, `SP_RARE6`, `RARE8_BPKVJQXZ`, `SP_RARE8`, `RARE10_GYBPKV`, `SP_RARE10`.
2. **Part 2 (Exact `prev_c`-bounded `OMIT_PREV K=27`, `22` viable strides, `7,568` rules):** Same `8` sparse rare-letter and `space + rare-letter` clusters.
3. **Part 3 (Exact `prev_c`-bounded `OMIT_PREV K=27`, `22` viable strides, `15,136` rules):** All `16` untested rare/medium single-letter interior triggers `{l, c, u, m, w, f, g, y, p, b, v, k, j, x, q, z}` across all `43` catalog `B`.

## Planted Calibrations

- Plain `SP_RARE6 = {0, j, k, q, v, x, z}`, `MONGEAN_0`, `s=35`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=4,709`** (`PASS`).
- Exact `OMIT_PREV` single rare letter `'k'` (`{11}`), `MONGEAN_0`, `s=15`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=671`** (`PASS`).

## Results (`43` Catalog `B`)

| Part / Class | Rules | `NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `PL RARE4_JQXZ` | 3,526 | 3,516 | 0 | 10 | 64.73s |
| `PL SP_RARE4` | 3,526 | 3,518 | 0 | 8 | 53.25s |
| `PL RARE6_KVJQXZ` | 3,526 | 3,509 | 0 | 17 | 110.97s |
| `PL SP_RARE6` | 3,526 | 3,512 | 0 | 14 | 76.44s |
| `PL RARE8_BPKVJQXZ` | 3,526 | 3,497 | 0 | 29 | 160.84s |
| `PL SP_RARE8` | 3,526 | 3,510 | 0 | 16 | 97.20s |
| `PL RARE10_GYBPKV` | 3,526 | 3,470 | 0 | 56 | 101.71s |
| `PL SP_RARE10` | 3,526 | 3,510 | 0 | 16 | 102.79s |
| **Part 1 Subtotal (Plain Clusters)** | **28,208** | **28,042** (`99.4%`) | **0** | **166** | **767.93s** |
| `OM RARE4_JQXZ` | 946 | **946** | 0 | **0** | 71.38s |
| `OM SP_RARE4` | 946 | **946** | 0 | **0** | 70.42s |
| `OM RARE6_KVJQXZ` | 946 | 932 | 0 | 14 | 111.86s |
| `OM SP_RARE6` | 946 | 941 | 0 | 5 | 96.35s |
| `OM RARE8_BPKVJQXZ` | 946 | 733 | 0 | 213 | 138.29s |
| `OM SP_RARE8` | 946 | 913 | 0 | 33 | 88.92s |
| `OM RARE10_GYBPKV` | 946 | 724 | 0 | 222 | 77.78s |
| `OM SP_RARE10` | 946 | 934 | 0 | 12 | 73.53s |
| **Part 2 Subtotal (`OMIT` Clusters)** | **7,568** | **7,069** (`93.4%`) | **0** | **499** | **728.53s** |
| **Part 3 (`OMIT` 16 Rare Single Letters)** | **15,136** | **15,136** (`100.0%`) | **0** | **0** | **103.43s** |
| **Total** | **50,912** | **50,247** (`98.7%`) | **0** | **665** | **1,599.91s** |

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 Plain `K=27` (`82` strides) & exact `OMIT_PREV K=27` (`22` viable strides), space-pinned `d=0,3,8 => slot 0`, `max_r1=2`, across all `43` catalog `B` on the listed sparse rare-letter and `space + rare-letter` trigger classes.
- **Revisit condition:** Reopen for the `665` CAP rules, arbitrary non-catalog rare-letter subsets, or unknown arbitrary $B \in S_{83}$.
