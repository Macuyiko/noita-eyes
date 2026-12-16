# 100% Cluster-1-Free Tight 3-Panel Cluster-2 (`E4 + W4 + E5`) Exact R3 Sweep (`7,998` Rules)

- **Ledger ID:** `N1309`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_c2_tight_e4w4e5.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-2 solver, `500k` node cap, `prose=True`, `maxw=12`).

## Model & Breakthrough Over `N1293`

Uses **ZERO Cluster-1 (`E1`/`W1`/`E2`) equations, coordinates, or assumptions**. Resolves `N1293`'s `7,481 CAPs` (`W4`/`E5` alone) by incorporating the exact verified `E4` vs `E5` literal re-sync blocks directly from `data/corpus.json`:
- `E4[21:25) != E5[21:25)` -> `E4[25:28) == E5[25:28)`
- `E4[28] != E5[28]` -> `E4[29:32) == E5[29:32)`
- `E4[32:35) != E5[32:35)` -> `E4[35] == E5[35]`
- `E4[36:38) != E5[36:38)` -> `E4[38:41) == E5[38:41)`
- `E4[41] != E5[41]` -> `E4[42] == E5[42]`

For any single-slot trigger (`|TRIG|=1`), we soundly precompute `allowed_diff_block_masks(L, U0, U1)` for each differing block (`L=1, 2, 3, 4`) so accidental commutations/braid collisions are never pruned unsoundly. For non-commuting `(U0, U1)`, this pins `E5[23, 24, 28, 32, 33, 34, 36, 37, 41]` to `ORD` and applies all `9` synchronized `E4` ordinary-symbol constraints directly into the `M_mid` (`W4[34:67)~E5[33:66)`) + `W4[67]` insertion + `M_late` (`W4[68:101)~E5[66:99)`) joint 2-map 1-to-1 solver — achieving a **191x speedup** over `N1293`.

## Planted Calibration

- Arbitrary random $P_0 \in S_{83}$, `MONGEAN_0`, Plain `s=35`, `K=27` across 3-panel planted `(E4, W4, E5)`: **`status=1`, `nodes=1,025`** (vs `196,043` nodes in `N1293`) (`PASS`).

## Results (`43` Catalog `B`)

| Regime | Rules | `NO` | `SAT` | `CAP` (vs `N1293`) | Total Nodes | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `C2_TIGHT_PLAIN_K27_ALL82` | 3,526 | **3,526** | 0 | **0** (was 3,086) | 65,969,270 | 76.38s |
| `C2_TIGHT_PLAIN_K37_ALL82` | 3,526 | **3,243** | 0 | **283** (was 3,485) | 841,840,920 | 812.96s |
| `C2_TIGHT_OMIT_K27_V22` | 946 | **909** | 0 | **37** (was 910) | 124,238,155 | 145.58s |
| **Total** | **7,998** | **7,678** | **0** | **320** (was 7,481) | **1,032,048,345** | **1,034.92s** |

- **Independent cross-cluster confirmation:** With **zero Cluster-1 (`E1`/`W1`/`E2`) assumptions**, Cluster-2 (`E4+W4+E5`) alone strictly excludes **`100.0%` (`3,526/3,526`)** of Plain `K=27`, **`92.0%` (`3,243/3,526`)** of Plain `K=37`, and **`96.1%` (`909/946`)** of `OMIT_PREV K=27` across all `43` catalog `B`, with **`0 SAT`**.

## Scope & Revisit Condition

- **Scope:** Cluster-2 (`E4`, `W4`, `E5`) only, single-slot space trigger `|TRIG|=1`, `prose=True`, `maxw=12`, `43` catalog `B`, `500k` node cap.
- **Revisit condition:** Reopen for the `320` CAP rules (by adding `E4[68:98)~E5[69:99)` / `E4[68:102)~W4[71:105)`), multi-symbol triggers, or unknown arbitrary $B \in S_{83}$.
