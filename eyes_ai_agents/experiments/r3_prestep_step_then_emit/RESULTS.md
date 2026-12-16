# Extended PRE-STEP ("Step First, Emit Second") Arbitrary-Deck R3 Sweep (`179,078` Rules)

- **Ledger ID:** `N1308`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `r3_prestep_step_then_emit.py` (24-thread Numba arbitrary-deck $P_0 \in S_{83}$ Cluster-1 solver with full 4-map `H5+W1S+H1+H6` strict 1-to-1 distinctness + `W1[63:93)` replay, `300k` node cap).

## Model & Scope

Extends `N1242` / `N1253` on **PRE-STEP** ($P_{t+1} = P_t \circ U(p_t); c_t = P_{t+1}[p_t]$) to:
- Unrestricted adjacent triggers (`prose=False`, `K=27`) across all `43` catalog `B` × `82` strides,
- `OMIT_PREV` `K=27` & `K=37` (22 lag-viable strides) across all `43` catalog `B`,
- All `1,602` unique non-cyclic 2-shuffle products $B_1 \circ B_2$ across Plain `K=27` (`82` strides) & `OMIT_PREV` `K=27` (`22` lag-viable strides).

## Planted Calibrations

- PRE-STEP Plain `s=35`, `MONGEAN_0`, `K=27`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=507`** (`PASS`).
- PRE-STEP `OMIT_PREV` `s=15`, `MONGEAN_0`, `K=27`, arbitrary random $P_0 \in S_{83}$: **`status=1`, `nodes=5,334`** (`PASS`).

## Results

| Regime | Rules | `NO` | `SAT` | `CAP` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `PRE_43B_PLAIN_K27_ALL82` | 3,526 | 3,525 | 0 | 1 | 17.69s |
| `PRE_43B_PLAIN_K37_ALL82` | 3,526 | 3,523 | 0 | 3 | 177.55s |
| `PRE_43B_NOADJ_K27_ALL82` (`prose=False`) | 3,526 | 3,525 | 0 | 1 | 96.20s |
| `PRE_43B_OMIT_K27_V22` | 946 | 946 | 0 | 0 | 5.99s |
| `PRE_43B_OMIT_K37_V22` | 946 | 945 | 0 | 1 | 401.55s |
| `PRE_PROD_PLAIN_K27_ALL82` (`1,602` `B1*B2`) | 131,364 | 131,360 | 0 | 4 | 685.52s |
| `PRE_PROD_OMIT_K27_V22` (`1,602` `B1*B2`) | 35,244 | 35,244 | 0 | 0 | 427.99s |
| **Total** | **179,078** | **179,068** | **0** | **10** | **1,812.49s** |

## Scope & Revisit Condition

- **Scope:** Arbitrary-$P_0$ Cluster-1 PRE-STEP across all `43` catalog `B` (Plain `K=27/37`, `prose=False K=27`, `OMIT_PREV K=27/37 V22`) and all `1,602` unique `B1*B2` products (Plain `K=27` & `OMIT_PREV K=27 V22`).
- **Revisit condition:** Reopen for the `10` CAP rules, multi-symbol PRE-STEP triggers, or unknown arbitrary $B \in S_{83}$.
