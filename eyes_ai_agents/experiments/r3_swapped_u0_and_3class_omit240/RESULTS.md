# N1328 — Swapped Roles `(U_0 = non-R^s, B = R^s)` and `OMIT_PREV` All-240 Flagship 3-Class XGAK Sweep (`65,906` Rules)

## Motivation
Closes two previously 0%-tested arbitrary-deck (`S_83`) gaps:
1. **Swapped Roles `(U_0 = non-R^s, B = R^s)`:** In `N1243` and `N1274`, `B` (`U_1`, space generator) was always a non-cyclic shuffle, never a cyclic rotation `R^s`. Here ordinary letters apply a non-`R^s` shuffle `U_0` (`43` catalog shuffles, `910` sub-deck/split-deck rotations, `162` affine `MUL_a`/`AFF_{a,1}`) while spaces apply a cyclic rotation `B = R^s`.
2. **`OMIT_PREV` 3-Class `{letters, space, punct}` across all `16 x 15 = 240` ordered distinct flagship `(U_space, U_punct)` pairs** (`22` lag-viable strides `s in {9..19, 64..74}`, `mp in {1, 4}` -> `K in {28, 31}`), closing `N1324`'s primary revisit condition.

## Protocol & Calibrations
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Planted Calibrations (`100%` recovery):**
  - `SWAP PLAIN (MONGEAN_0, R^35) K=27` -> **`status=1`** (`2,292` nodes, `38` leaves)
  - `SWAP OMIT (FARO_OUT, R^14) K=27` -> **`status=1`** (`1,216` nodes, `7` leaves)
  - `3CLASS OMIT (MONGEAN_0, REV) mp=1 s=14` -> **`status=1`**

## Real-Corpus Results (`65,906` arbitrary-deck rules, `596.68s`, 24-thread Numba)
| Batch | Rules | Strict `NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|
| `SWAP_CAT43_PLAIN_K27` (`43 U_0 x 82 R^s`) | `3,526` | **`3,526` (`100%`)** | **`0`** | **`0`** | `37.66s` |
| `SWAP_CAT43_PLAIN_K37` (`43 U_0 x 82 R^s`) | `3,526` | **`3,526` (`100%`)** | **`0`** | **`0`** | `9.39s` |
| `SWAP_CAT43_OMIT_K27` (`43 U_0 x 82 R^s`) | `3,526` | **`3,526` (`100%`)** | **`0`** | **`0`** | `24.88s` |
| `SWAP_SUB910_PLAIN_K27` (`910 U_0 x 10 R^s`) | `9,100` | **`8,996` (`98.9%`)** | **`0`** | `104` | `64.06s` |
| `SWAP_SUB910_OMIT_K27` (`910 U_0 x 10 R^s`) | `9,100` | **`8,521` (`93.6%`)* ** | **`0`** | `579` | `123.08s` |
| `SWAP_AFF162_PLAIN_K27` (`162 U_0 x 82 R^s`) | `13,284` | **`13,284` (`100%`)** | **`0`** | **`0`** | `22.22s` |
| `SWAP_AFF162_OMIT_K27` (`162 U_0 x 82 R^s`) | `13,284` | **`13,284` (`100%`)** | **`0`** | **`0`** | `85.46s` |
| `3CLASS_OMIT_240P_mp1_K28` (`240 pairs x 22 s`) | `5,280` | **`5,278` (`99.96%`)** | **`0`** | `2` | `107.08s` |
| `3CLASS_OMIT_240P_mp4_K31` (`240 pairs x 22 s`) | `5,280` | **`4,553` (`86.2%`)** | **`0`** | `727` | `122.91s` |
| **Total** | **`65,906`** | **`64,494` (`97.86%`)** | **`0`** | **`1,412`** | **`596.68s`** |

- `*` In `SWAP_SUB910_OMIT_K27`, `5` coarse-relaxation hits on `B = R^70` (`PREF27_R10`, `PREF39_R13`, `SP39_39_P13`, `SP39_39_M13`, `SP27x3_R10`, all having `U_0` order `3` or `27`) were immediately tested under exact `prev_c`-bounded `OMIT_PREV` (`solve_mt_omit_exact`, `500k` cap) -> **all `5/5` strictly refuted `status=0`** in `2,263..5,282` nodes!

## Scope & Revisit Condition
- Excludes arbitrary-deck Swapped `(U_0 = non-R^s, B = R^s)` across all `43` catalog shuffles, `162` affine maps, and `910` sub-deck rotations (`10` key `R^s`), plus `OMIT_PREV` 3-Class `{letters, space, punct}` across all `240` ordered flagship `(U_space, U_punct)` pairs (`22` viable strides).
- Reopen only for the `1,412` capped rules, non-catalog `U_0` / `U_space` / `U_punct in S_83`, or `OMIT_PREV` strides outside the `22` lag-viable values.
