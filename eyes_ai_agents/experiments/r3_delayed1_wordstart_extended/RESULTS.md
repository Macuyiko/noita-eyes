# Extended `DELAYED-BY-1` (Word-Start Trigger) Arbitrary-Deck R3 Sweep (`172,026` Rules)

- **Ledger ID:** `N1322`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_delayed1_wordstart_extended.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver, both `pz24 in {0, 1}` initial parities, full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` delayed-by-1 replay, `maxw=12`, `300k` cap).

## Model & Scope

Closes `N1242`'s revisit conditions on **DELAYED-BY-1 (word-start trigger)**: space steps by $R^s$ and the *first letter of the next word* (`prev_z == 1`) steps by $B$:
- All `43` catalog `B`: unrestricted adjacent triggers (`prose=False`, Plain `K=27`, all `82` strides), `OMIT_PREV K=27` & `K=37` (`22` lag-viable strides).
- All `1,602` unique non-cyclic 2-shuffle products $B_1 \circ B_2$: Plain `K=27` (`82` strides) & `OMIT_PREV K=27` (`22` lag-viable strides).

## Planted Calibrations

- `DELAYED-BY-1` Plain `s=35`, `MONGEAN_0`, `K=27`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=411`** (`PASS`).
- `DELAYED-BY-1` `OMIT_PREV` `s=15`, `MONGEAN_0`, `K=27`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=1,289`** (`PASS`).

## Results

| Regime | Rules | `NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `D1_43B_NOADJ_K27_ALL82` (`prose=False`) | 3,526 | 3,524 | 0 | 2 | 56.05s |
| `D1_43B_OMIT_K27_V22` | 946 | **946** | 0 | **0** | 8.46s |
| `D1_43B_OMIT_K37_V22` | 946 | 762 | 0 | 184 | 134.37s |
| `D1_PROD_PLAIN_K27_ALL82` (`1,602` `B1*B2`) | 131,364 | 131,354 | 0 | 10 | 446.49s |
| `D1_PROD_OMIT_K27_V22` (`1,602` `B1*B2`) | 35,244 | **35,244** | 0 | **0** | 370.88s |
| **Total** | **172,026** | **171,830** (`99.89%`) | **0** | **196** | **1,016.25s** |

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 `DELAYED-BY-1` (`pz24 in {0, 1}`) across all `43` catalog `B` (`prose=False K=27`, `OMIT K=27/37 V22`) and all `1,602` unique `B1*B2` products (Plain `K=27` & `OMIT K=27 V22`).
- **Revisit condition:** Reopen for the `196` CAP rules, multi-symbol delayed triggers, or unknown arbitrary $B \in S_{83}$.
