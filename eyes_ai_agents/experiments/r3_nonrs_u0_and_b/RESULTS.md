# N1333 — Arbitrary-Deck General Non-Cyclic `(U_0 = non-R^s, B = non-R^s)` 2-Class XGAK (`12,888` Rules)

## Motivation
Every prior arbitrary-deck (`P_0 in S_83`) XGAK sweep (`~14.05M` rules through `N1330`) constrained at least one generator (`U_0` or `B`) to be a pure cyclic shift `R^s`. This experiment removes that restriction completely by pairing non-cyclic ordinary-letter updates `U_0` with non-cyclic space updates `B`.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** `solve_general_u0_u1` (sound 1-card forward opening `openD` on `W1[1:25)`, backward `remW`/`remE` lookahead, FastH5 orbit union-find + `E1[25:29)`/`E1[33:37)` narrowing, joint `W1S`/`H1`/`H6` 4-map verification; `d=0` unconstrained).
- **Mandatory Planted Arbitrary-Deck Calibrations (`U_0 = FARO_OUT, B = MONGEAN_0, K=27`):**
  - Plain `K=27`: **`status=1`** (`302` nodes, `47` leaves).
  - `OMIT_PREV K=27`: **`status=1`** (`302` nodes, `37` leaves).

## Real-Corpus Results (`12,888` arbitrary-deck rules, `53.16s` + `3s` audit, 24-thread Numba)
| Sweep | Rules | `NO` | `SAT` | `CAP` | Notes |
|---|---:|---:|---:|---:|---|
| `CAT43x42_PLAIN_K27_PROSE` (`no_adj=T, mw=12`) | `1,806` | `1,806` | `0` | `0` | `7.70s` |
| `CAT43x42_PLAIN_K27_UNRES` (`no_adj=F, mw=0 -> 20`) | `1,806` | `1,806` | `0` | `0` | `175` `mw=0` hits were `5` order-2 involutions (`REV_HALF0/1/BOTH/42_41, INV83`) with `0` spaces; `0/175` survive `mw=20` (`no_adj=F`)! |
| `CAT43x42_PLAIN_K37_PROSE` (`no_adj=T, mw=12`) | `1,806` | `1,806` | `0` | `0` | `4.44s` |
| `CAT43x42_OMIT_K27_PROSE` (`no_adj=T, mw=12`) | `1,806` | `1,806` | `0` | `0` | `10.13s` |
| `AFF162xFLAG16_PLAIN_K27` (`162` affine `U_0 x 16 B`) | `2,592` | `2,592` | `0` | `0` | `2.34s` |
| `AFF162xFLAG16_OMIT_K27` (`162` affine `U_0 x 16 B`) | `2,592` | `2,592` | `0` | `0` | `13.96s` |
| `FLAG240_PLAIN_K42_PROSE` (`240` flagship pairs) | `240` | `240` | `0` | `0` | `1.45s` |
| `FLAG240_OMIT_K42_PROSE` (`240` flagship pairs) | `240` | `183` | `0` | `57` | `2` coarse hits (`(REV_HALF0, REV_HALF1)` & `(REV_BOTH_HALF, REV_HALF1)`) generate `|<U_0,B>| = 4` (`Z_2 x Z_2`), strictly impossible by `N785` (`>=5` states). |
| **Total** | **`12,888`** | **`12,831` (`99.56%`)** | **`0`** | **`57`** | `0` valid `SAT` |

## Scope Boundary
Excludes the `12,831` proven-`NO` arbitrary-deck `(U_0 = non-R^s, B = non-R^s)` catalog/affine pairs under the stated `(K, no_adj, max_wlen)` bounds and Cluster-1 `H5`/`W1S`/`H1`/`H6`/`E1` alignment. Does not exclude the `57` `CAP` `OMIT K=42` pairs or unenumerated non-catalog `U_0, B`.
