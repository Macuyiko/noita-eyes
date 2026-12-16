# N1275: B-Independent 160M-Seed `P_0` Screen Across 7 More Game-Dev / Stdlib PRNGs (Plain & `OMIT_PREV`, 2.24B Decks)

## 1. Scope & Calibration
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive.
- **Zero `B` assumptions:** Valid for **any** arbitrary unknown secret `B in S_83`.
- **PRNGs (`14` variants × `160M` seeds `0..10M` + Unix `2017-01-01..2021-10-01` = `2.24B` unique `P_0` decks):**
  - Numerical Recipes LCG (`1664525*s + 1013904223`, BWD/FWD)
  - `xorshift32` (Marsaglia `13,17,5`, BWD/FWD)
  - `splitmix64` (BWD/FWD)
  - `PCG32` (`XSH-RR`, `inc=1`, BWD/FWD)
  - `MSVC30` (`(rand()<<15)|rand()`, BWD/FWD)
  - Borland LCG (`22695477*s + 1`, BWD/FWD)
  - Java / `drand48` 48-bit LCG (`25214903917*s + 11 mod 2^48`, BWD/FWD)
- **Layouts & modes:** BOTH Plain `R^s` AND exact `OMIT_PREV R^s` × `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`) × `shift_t0 in {0, 1}`.
- **Calibration:** Planted `XORSHIFT32_BWD` Plain (`seed=1600000321, s=35`) recovered `found=True`.

## 2. Results (`140.0s` total, 24-thread Numba)
| PRNG (`160M` seeds) | Plain (`tot / F2 / F4`) | `OMIT_PREV` (`tot / F2 / F4`) | Time |
|---|---:|---:|---:|
| `NUMREC_BWD` | 57 / 0 / 0 | 15 / 2 / 0 | 7.09s |
| `NUMREC_FWD` | 63 / 2 / 0 | 24 / 2 / 0 | 6.42s |
| `XORSH32_BWD` | 73 / 0 / 0 | 12 / 0 / 0 | 7.49s |
| `XORSH32_FWD` | 70 / 3 / 0 | 19 / 1 / 0 | 6.82s |
| `SPLITM64_BWD` | 69 / 0 / 0 | 18 / 1 / 0 | 7.54s |
| `SPLITM64_FWD` | 42 / 1 / 0 | 14 / 2 / 0 | 9.31s |
| `PCG32_BWD` | 72 / 0 / 0 | 17 / 0 / 0 | 13.41s |
| `PCG32_FWD` | 61 / 1 / 0 | 25 / 1 / 0 | 12.60s |
| `MSVC30_BWD` | 67 / 0 / 0 | 19 / 2 / 0 | 12.81s |
| `MSVC30_FWD` | 60 / 0 / 0 | 22 / 0 / 0 | 12.05s |
| `BORLAND_BWD` | 52 / 0 / 0 | 15 / 1 / 0 | 12.45s |
| `BORLAND_FWD` | 76 / 3 / 0 | 28 / 4 / 0 | 11.48s |
| `JAVA48_BWD` | 79 / 3 / 0 | 16 / 2 / 0 | 12.84s |
| `JAVA48_FWD` | 58 / 1 / 0 | 20 / 2 / 0 | 11.72s |
| **Total (`2.24B` decks)** | **899 / 14 / 0** | **264 / 20 / 0** | **140.0s** |

- **`total_F4 (NOSP_6) = 0`** across all `2.24B` decks in both Plain and `OMIT_PREV`.
- All strong `F2` candidates inspected directly (`searcv`, `ela_/else_`, `sun_/such_`, `whicht`, `now_/none_`, `new_/next_`, `can_/cast_`, `severx`, `all_/also_`, `her_/heat_`) -> birthday-paradox noise, **`0` coherent 6-char openings**.
- **Cumulative `B`-independent `P_0` coverage (`N1268` + `N1270` + `N1272` + `N1275`):** **`4.64 BILLION`** unique PRNG `P_0` decks (`29` PRNG variants × `160M` seeds) + **`21,643`** non-PRNG structured/keyword `P_0` decks across BOTH Plain and `OMIT_PREV` = **`0` coherent hits**.
