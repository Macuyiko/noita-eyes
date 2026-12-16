# 100% Cluster-1-Free & Cluster-2-Free Independent 3-Panel Cluster-3 (`W2 + W3 + E3`) Exact R3 Sweep (`4,472` Rules)

- **Ledger ID:** `N1314`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_c3_w2w3e3_independent.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-3 solver, `500k` node cap, `prose=True`, `maxw=12`).

## Model & Scope

Uses **ZERO Cluster-1 (`E1`/`W1`/`E2`) and ZERO Cluster-2 (`E4`/`W4`/`E5`) equations, coordinates, or assumptions**. Exploits the exact verified 3-way Cluster-3 isomorph directly from `data/corpus.json` (confirmed at $p < 10^{-9}$ by the 3-way aligned rare `lag=2` repeat `W2[21]=W2[23]=12`, `W3[26]=W3[28]=19`, `E3[27]=E3[29]=13`):
- Shared opening `W2[1:6) == W3[1:6) == E3[1:6)` $\implies P_6^{W2} = P_6^{W3} = P_6^{E3} = I$.
- Short private divergences: `W2[6:12)` (`6` chars), `W3[6:17)` (`11` chars), `E3[6:18)` (`12` chars).
- Triple-locked 23-char 3-way isomorph: `W2[12:35) ~ W3[17:40) ~ E3[18:41)` (`M_{23}`, `M_{2E}`, `M_{3E}` with **exact fixed point `81 -> 81`** at `W3[29] == E3[30] == 81`), enforcing joint 3-way 1-to-1 slot distinctness + 23-step DFS.

## Planted Calibration

- Arbitrary random $P_0 \in S_{83}$, 3-panel planted `(W2, W3, E3)`, `MONGEAN_0`, Plain `s=35`, `K=27` (with `fp=-1`): **`status=1`, `nodes=29`** (`PASS`).

## Results (`43` Catalog `B`)

| Regime | Rules | `NO` | `SAT` | `CAP` | Total Nodes | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `C3_W2W3E3_PLAIN_K27` (all 82 strides) | 3,526 | **3,526** | 0 | **0** | 1,800,355 | 105.45s |
| `C3_W2W3E3_OMIT_K27` (22 lag-viable strides) | 946 | **946** | 0 | **0** | 4,329,944 | 73.03s |
| **Total** | **4,472** | **4,472** | **0** | **0** | **6,130,299** | **178.48s** |

- **Triple-Cluster Independent Confirmation:** Together with Cluster-1 (`E1/W1/E2`) and Cluster-2 (`E4/W4/E5`, `N1309`), ALL THREE disjoint clusters of the 9-panel corpus now **independently prove `100.0%` (`3,526/3,526 NO`, `0 CAP`)** for Plain `K=27` across all `43` catalog `B`, and Cluster-3 additionally proves **`100.0%` (`946/946 NO`, `0 CAP`)** for `OMIT_PREV K=27` with zero Cluster-1 or Cluster-2 assumptions.

## Scope & Revisit Condition

- **Scope:** Cluster-3 (`W2`, `W3`, `E3`) only, single-slot space trigger `|TRIG|=1`, `prose=True`, `maxw=12`, `K=27`, `43` catalog `B`.
- **Revisit condition:** Reopen for wider `K=37..52`, `prose=False`, multi-symbol triggers, or unknown arbitrary $B \in S_{83}$.
