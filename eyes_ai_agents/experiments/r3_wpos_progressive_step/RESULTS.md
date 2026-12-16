# N1327 — Word-Position Progressive Step `U_0(wpos) = R^{(s_0 + d * wpos) mod 83}` Arbitrary-Deck R3 Sweep (`140,104` Rules)

## Motivation
Tests a previously 0%-covered right-action mechanism fully consistent with all corpus hallmarks (`pos 0` sync, `E1/W1` & `E4/E5` same-length literal re-syncs under `N1313`, `0/24` commuting squares, fixed points `17, 81`, and all `12` constant-bijection non-literal isomorphs): inside each word (`wpos = 0, 1, 2, ...`), letter `wpos` advances the deck by `R^{(s_0 + d * wpos) mod 83}` (e.g. `s_0=1, d=1` = triangular stepping `1, 2, 3, ...`), and space (`p == 0`) applies `B` and resets `wpos = 0`.

## Protocol & Calibrations
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver looping over ALL valid initial `w0 in 0..8` at `pos 25`, exact `wpos` consistency at `W1S` (`wl63 == wl33`), `H6` (`wlE70 == wlW60`), and `H1` (`wlE74 == wlE39`), full 4-map `H5 + W1S + H1 + H6` strict 1-to-1 distinctness + `W1[63:93)` replay (`200k` node cap).
- **Planted Calibrations (`100%` recovery):**
  - `PLAIN w0=0 s0=1 d=1 (triangular)` + `MONGEAN_0` -> **`status=1`**
  - `PLAIN w0=3 s0=17 d=5` + `MONGEAN_0` -> **`status=1`**
  - `OMIT_PREV w0=0 s0=14 d=1` + `MONGEAN_0` -> **`status=1`**

## Real-Corpus Results (`140,104` arbitrary-deck rules, `372.59s`)
| Batch | Rules | `NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|
| `WPOS_PROG_CAT43_PLAIN_K27` (`43 B x 83 s0 x 12 key d`) | `42,828` | **`42,828` (`100%`)** | **`0`** | **`0`** | `134.78s` |
| `WPOS_PROG_CAT43_OMIT_K27` (`43 B x 83 s0 x 12 key d`) | `42,828` | **`42,825` (`99.99%`)** | **`0`** | `3` | `113.13s` |
| `WPOS_PROG_ALL6806_TOP8_K27` (`8 flagship B x ALL 6,806 (s0, d)`) | `54,448` | **`54,448` (`100%`)** | **`0`** | **`0`** | `124.68s` |
| **Total** | **`140,104`** | **`140,101` (`99.998%`)** | **`0`** | **`3`** | **`372.59s`** |

## Scope & Revisit Condition
- Excludes arbitrary-deck Word-Position Progressive Step `R^{(s_0 + d * wpos) mod 83}` (`K=27`, prose `no_adj, max_wlen=12`, `h5W[0]=space`) across all `43` catalog `B` × `12` key slopes (Plain & `OMIT_PREV`) and exhaustively across all `6,806` `(s_0, d)` pairs for the Top `8` flagship `B`.
- Reopen only for `K > 27`, nonlinear `s(wpos)` schedules, non-catalog/arbitrary `B in S_83`, or the `3` capped `OMIT_PREV` rules.
