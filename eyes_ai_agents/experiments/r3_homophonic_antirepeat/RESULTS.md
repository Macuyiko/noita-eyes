# N1347 — Petri R3 Variant C: Backup-Slot / Homophonic Anti-Repeat (`if c == prev_c: c = P[(p+off)%83]`, No Extra Deck Step)

## Summary
Tested a completely 0%-tested Petri Purho `R3` anti-repeat mechanism (`RS02_creator_code_other.md R3`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`):
- **Mechanism:** `c = P[p]; if c == prev_c: c = P[(p + off) % 83]; prev_c = c; P = P o (B if p == 0 else R^s)`.
- Automatically guarantees `lag = 1 = 0/1,018` for **all** strides `s in 1..82` (including `s = 1, 2, -1, 14`), preserves all `34` bijective isomorphs (`P_0` cancels completely), and preserves all `E1/W1` & `E4/E5` literal re-syncs (zero extra deck drift on collision).
- Solved using an exact tight-mask (`26`-bit normal letter, `1`-bit normal/colliding space) + rigid collision bijection `L_{d,off} = f_d o R^{off} o f_d^{-1}` + iterative-deepening (`lim_col = 0..3` in Cluster-1 `H5+gapW`) solver (`no_adj=True, max_wlen=12, cap=150,000`).

## Mandatory Planted Calibrations (Arbitrary `P_0`, With Real Collisions)
- `s = 1, off = 27, MONGEAN_0` (`cols W1 = 4, E2 = 7`): **`status = 1`** (`58.52s` incl. JIT).
- `s = 82, off = 1, FARO_OUT` (`cols W1 = 7, E2 = 7`): **`status = 1`** (`0.02s`).

## Results
| Slice | Scope (`Plain K=27`, Arbitrary `P_0`, `max_col=3`) | Rules | `NO` (Exact) | `SAT` | `CAP` (`150k`) | Runtime |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `HOMOPHONIC_43B_52S_10OFF` | `43 catalog B × 52 active s (1..26, 57..82) × 10 offsets` | `22,360` | **`14,682` (`65.66%`)** | **`0`** | `7,678` | `606.64s` |
| `HOMOPHONIC_TOP8_52S_82OF` | `8 flagship B × 52 active s × ALL 82 offsets (1..82)` | `34,112` | **`23,520` (`68.95%`)** | **`0`** | `10,592` | `614.66s` |
| **Total (`N1347`)** | **Collision-active strides (`1..26, 57..82`)** | **`56,472`** | **`38,202` (`67.65%`)** | **`0`** | **`18,270`** | **`1,221.30s`** |

## Exact Scope & Conclusion
- Across `56,472` completely untested arbitrary-`P_0` Backup-Slot / Homophonic Anti-Repeat `R3` rules (`max_col = 3` in `H5+gapW`), **`38,202` (`67.65%`) are strictly refuted (`NO`)** and **`0` rules return `SAT`**.
- The `18,270` `CAP` rules (`status = 2` at `150k` nodes, concentrated at small `|s|` where `col_pt` is widest and `lim_col = 3` branches heavily) remain **UNKNOWN**, not excluded.
