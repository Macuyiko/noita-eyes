# N1341 — Arbitrary-Deck `OMIT_PREV` Petri `D3` Single-Card Moves (`D3-A`: `100% NO` Through `K=52`, `D3-C`: `94.15% NO` at `K=27`)

## Motivation
In `OMIT_PREV` (`c = deck_without_prev_c[p]`), `lag = 1` repeats are automatically `0` for every `(X, s)` and `(d, s)` — reopening tiny natural single-card moves like adjacent swap `d = 1, s = 0/1` and `swap(q, 82) o R^1` that Plain `K=27` forbade. This experiment tests all `6,889` `(X, s)` pairs of `OMIT_PREV D3-A` (`K=27, 37, 42, 52`) and all `6,806` `(d, s)` pairs of `OMIT_PREV D3-C` (`K=27`) for arbitrary `P_0 in S_83`.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** Exact sound `OMIT_PREV` 1-card iterative forward-backward propagation (`q in [0..K]`, `|q_a - q_b| <= 1` dilated plaintext ties across the `7` confirmed isomorphs + literal prefixes, singleton elimination, `83`-slot bipartite matching) + opening-first MRV-DFS (`cap=500`) on `D3-C` survivors (`test_d3ac_omit_prev.py`, `test_d3ac_omit_finisher.py`).
- **Mandatory Planted `OMIT_PREV` Calibrations (`K=27`):**
  - `D3-A OMIT (X=82, s=1)`: **`ok=1`**
  - `D3-C OMIT (d=1, s=1)`: **`ok=1`**

## Real-Corpus Results (`34,362` `(param, s, K)` rules, `505.8s`, 24-thread Numba)
| Family | Mode | Pairs | `NO` | `SAT` | `CAP` / Surv | Time |
|---|---|---:|---:|---:|---:|---:|
| `D3-A OMIT_PREV`: `swap(q, X) o R^s` | `K=27` | `6,889` | **`6,889` (`100.00%`)** | **`0`** | **`0`** | `1.76s` |
| `D3-A OMIT_PREV`: `swap(q, X) o R^s` | `K=37` | `6,889` | **`6,889` (`100.00%`)** | **`0`** | **`0`** | `3.38s` |
| `D3-A OMIT_PREV`: `swap(q, X) o R^s` | `K=42` | `6,889` | **`6,889` (`100.00%`)** | **`0`** | **`0`** | `0.17s` |
| `D3-A OMIT_PREV`: `swap(q, X) o R^s` | `K=52` | `6,889` | **`6,889` (`100.00%`)** | **`0`** | **`0`** | `0.20s` |
| `D3-C OMIT_PREV`: `swap(q, (q+d)%83) o R^s` | `K=27` | `6,806` | **`6,408` (`94.15%`)** | **`0`** | `398` | `12.59s + 487.74s` |

## Scope Boundary
Unconditionally excludes **100.000% (`6,889 / 6,889`)** of `OMIT_PREV D3-A` (`swap(q, X) o R^s`) for all `K <= 52` and **94.15% (`6,408 / 6,806`)** of `OMIT_PREV D3-C` (`swap(q, (q+d)%83) o R^s`, incl. all `d=1` adjacent swaps) at `K=27` for arbitrary `P_0 in S_83` under the `7` confirmed isomorph + literal-prefix ties. Does not exclude the `398` capped `D3-C OMIT K=27` pairs, `K > 52` for `D3-A`, or `D3 + B` hybrids with a separate space permutation.
