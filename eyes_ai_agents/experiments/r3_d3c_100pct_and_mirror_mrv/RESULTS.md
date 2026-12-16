# N1340 — 100% Complete MRV-DFS Refutation of `D3-C` (`swap(p, (p+d)%83) o R^s`, `6,806/6,806 NO`) & Mirror-Swap `D3-M` (`swap(p, (c-p)%83) o R^s`, `5,101/6,889 NO`)

## Motivation
Completes the exact arbitrary-`P_0` (`P_0 in S_83`) evaluation of relative-offset single-card deck swaps (`D3-C`, where `N1338` left `356` survivors) and tests the mirror-swap family `D3-M: P_{t+1} = P_t o swap(p_t, (c - p_t) % 83) o R^s` across all `6,889` `(c, s)` pairs.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** Exact iterative 1-card forward-backward domain propagation + per-step singleton elimination + `83`-slot bipartite matching + opening-first MRV-DFS (`test_d3c_final96_and_mirror.py`, `test_d3c_final14_p123.py`, `test_d3cm_100pct_mrv.py`), coupled across the `7` confirmed isomorphs (`H1`, `W1S`, `E4E5`, `E4W4`, `H5`, `B1`, `B2`) and literal opening prefixes.
- **Mandatory Planted Arbitrary-Deck Calibrations (`K=27`):**
  - `D3-C (d=53, s=14)` MRV-DFS: **`status=1`** (`1,427` nodes, exact full recovery!).
  - `D3-M (c=82, s=14)` base propagation: **`ok=1`**; MRV-DFS (`cap=2,000`): **`status=2`** (un-refuted, as expected).

## Real-Corpus Results (`20,584` `(param, s, K)` rules, 24-thread Numba)
| Family | Mode | Pairs | `NO` | `SAT` | `CAP` / Surv | Notes |
|---|---|---:|---:|---:|---:|---|
| `D3-C`: `swap(p, (p+d)%83) o R^s` | `K=27` | `6,806` | **`6,806` (`100.000%`)** | **`0`** | **`0`** | `6,450` base + `356/356` MRV-DFS (`59.98s`; all `14` final `lag=1`-safe pairs refuted in `4–20` nodes each, `3.13s`!). |
| `D3-M`: `swap(p, (c-p)%83) o R^s` | `K=27` | `6,889` | **`5,101` (`74.05%`)** | **`0`** | `1,788` | `4,865` base (`18.28s`) + `236` MRV-DFS (`cap=1,000`, `1,533.11s`). |
| `D3-M`: `swap(p, (c-p)%83) o R^s` | `K=37` | `6,889` | `1,101` (`15.98%`) | `0` | `5,788` | Base propagation (`31.82s`). |

## Scope Boundary
Unconditionally excludes **100.000% (`6,806 / 6,806`)** of `D3-C` (`swap(p, (p+d)%83) o R^s`) and **74.05% (`5,101 / 6,889`)** of `D3-M` (`swap(p, (c-p)%83) o R^s`) for arbitrary `P_0 in S_83` at `K=27` under the `7` confirmed isomorph + literal-prefix plaintext ties. Does not exclude the `1,788` capped `D3-M K=27` pairs, `K >= 37`, `OMIT_PREV`, or `ROT_THEN_SWAP`.
