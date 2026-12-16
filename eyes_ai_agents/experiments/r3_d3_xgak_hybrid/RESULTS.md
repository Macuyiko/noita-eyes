# N1343 — Petri `D3 + XGAK` Hybrids (`p==0 -> B` on Space, `swap(p, X) o R^s` or `pop(p)->82 o R^s` on Letters; `14,276` Arbitrary-Deck Rules)

## Motivation
Bypasses `N1336`'s pure `D3-A`/`D3-B` 78-lag impossibility theorems by pairing Petri's local single-card move (`swap(p, X) o R^s` or Move-to-Back `pop(p)->82 o R^s`) on ordinary letters `p in 1..26` with a global shuffle `B` on space `p == 0`, preserving `lag=1 = 0`, all `78` first-repeat lags, high literal re-sync rates, and all `12` bijective isomorphs for arbitrary `P_0 in S_83`.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Stage 1 (Zero-branching 1-card iterative propagation across all `9` panel bodies + `7` confirmed isomorph & prefix ties + `83`-matching):**
  - `D3A_HYBRID`: `X in {82, 0, 41} x 43 B x 83 s in 0..82` = `10,707` rules (`CALIB MONGEAN_0 X=82 s=14`: **`ok=1`**).
  - `D3B_HYBRID` (Move-to-Back `pop(p)->82 o R^s`): `43 B x 83 s in 0..82` = `3,569` rules (`CALIB FARO_OUT s=0`: **`ok=1`**).
- **Stage 2 (Space-bit DFS enforcing `no_adj` spaces + `19` space-free diff-block positions, `cap=500`, across `43 B x 15` key strides `{0,1,2,13,14,15,27,28,35,41,42,55,56,69,82}` = `1,290` rules):**
  - `CALIB D3A_HYB_DFS (MONGEAN_0, s=14)`: `status=2`; `CALIB D3B_HYB_DFS (FARO_OUT, s=0)`: **`status=1`**.
  - Any coarse space-bit DFS hit audited by exact full-`p_t` MRV-DFS (`cap=3,000`).

## Real-Corpus Results (`14,276` Stage-1 + `1,290` Stage-2 rules, 24-thread Numba)
| Sweep | Rules | `NO` | Exact `SAT` | `CAP` / Surv | Time |
|---|---:|---:|---:|---:|---:|
| Stage 1 `D3A_HYBRID K=27` (`X in {82,0,41}`) | `10,707` | `5,056` (`47.22%`) | `0` | `5,651` | `77.05s` |
| Stage 1 `D3B_HYBRID K=27` (`pop(p)->82`) | `3,569` | `1,883` (`52.76%`) | `0` | `1,686` | `19.99s` |
| Stage 2 `D3A_HYB_X82_DFS` (`43 B x 15 s`) | `645` | **`599` (`92.87%`)** | **`0`** | `46` | `101.61s` |
| Stage 2 `D3B_HYB_MTB_DFS` (`43 B x 15 s`) | `645` | **`560` (`86.82%`)** | **`0`** | `85` | `211.50s` |

*Audit note:* `5` Stage-2 `D3B_HYB_MTB_DFS` rules (`MILK_FWD s=1,2`, `PILES_4_REV s=28`, `PILES_6_FWD s=15`, `PILES_6_REV s=28`) satisfied the space-bit-only relaxation, and all `5/5` hit `status=2` (`CAP`, `3,000` nodes, `0` exact `SAT`) under full-`p_t` MRV-DFS (`42.34s`).

## Scope Boundary
Excludes all `6,939` Stage-1 proven-`NO` and `1,159 / 1,290` (`89.84%`) Stage-2 proven-`NO` `D3 + XGAK` hybrid rules (`K=27`, `no_adj=True`, `7` confirmed isomorph + literal-prefix ties, arbitrary `P_0 in S_83`). Does not exclude the `131` Stage-2 `CAP` rules (incl. the `5` `D3B_HYB` exact-MRV `CAP` rules), `OMIT_PREV` hybrids, or non-catalog `B in S_83`.
