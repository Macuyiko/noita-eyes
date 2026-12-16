# Wide-Alphabet (`K=37..60` Plain & `K=37..52` `OMIT_PREV`) Independent 3-Panel Cluster-3 (`W2 + W3 + E3`) R3 Sweep

- **Ledger ID:** `N1315`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_c3_wide_and_noadj.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ standalone Cluster-3 solver, `500k` node cap, `prose=True`, `maxw=12`).

## Model & Planted Calibration

Maps the exact standalone discriminating power of the `23`-char 3-way Cluster-3 isomorph (`W2[12:35) ~ W3[17:40) ~ E3[18:41)`, `M_{W3->E3}` fixed point `81 -> 81`, zero Cluster-1/Cluster-2 equations) across wide alphabets `K = 37..60` Plain and `K = 37..52` `OMIT_PREV` on all `43` catalog `B`.
- Planted wide `OMIT_PREV K=52`, `MONGEAN_0`, `s=15`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=383,527`** (`PASS`).

## Results (`43` Catalog `B`)

| Regime | Rules | `NO` | Standalone `SAT` | `CAP` | Total Nodes | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `C3_PLAIN_K37_ALL82` | 3,526 | **3,416** (`96.9%`) | 110 | 0 | 80,484,486 | 305.53s |
| `C3_PLAIN_K45_ALL82` | 3,526 | 518 | 3,006 | 2 | 155,087,375 | 142.25s |
| `C3_PLAIN_K52_ALL82` | 3,526 | 334 | 3,190 | 2 | 44,275,852 | 49.56s |
| `C3_PLAIN_K60_ALL82` | 3,526 | 329 | 3,196 | 1 | 12,943,227 | 33.27s |
| `C3_OMIT_K37_V22` | 946 | **481** (`50.8%`) | 425 | 40 | 156,256,743 | 150.06s |
| `C3_OMIT_K45_V22` | 946 | 96 | 850 | 0 | 30,560,858 | 21.95s |
| `C3_OMIT_K52_V22` | 946 | 88 | 858 | 0 | 4,793,397 | 11.89s |
| **Total** | **16,942** | **5,262** | **11,635** | **45** | **484,408,938** | **714.51s** |

- At Plain `K=37`, standalone Cluster-3 alone independently refutes **`3,416 / 3,526` (`96.9%`)** with `0 CAP` (all `110` standalone Cluster-3 survivors are already strictly refuted on Cluster-1 `N1214`/`N1235`). At `K >= 45` Plain and `K >= 37` `OMIT_PREV`, the 23-char Cluster-3 window alone becomes underdetermined, though it still independently refutes `481/946` (`50.8%`) of `OMIT_PREV K=37` and `329/3,526` of Plain `K=60` (e.g., rules incompatible with fixed point `81 -> 81` + aligned `lag=2` repeats).

## Scope & Revisit Condition

- **Scope:** Standalone Cluster-3 (`W2`, `W3`, `E3`) wide-`K` calibration and exclusion map across `43` catalog `B`.
- **Revisit condition:** Reopen by coupling Cluster-3 with the cross-cluster `E3[63:91)~E4[72:100)` or `E3[86:109)~W1[55:78)` bridges for wide `OMIT_PREV K=45..52`.
