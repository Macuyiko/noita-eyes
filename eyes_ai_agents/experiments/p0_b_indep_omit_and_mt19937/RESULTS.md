# N1270: Exact `OMIT_PREV` + C++11 `std::mt19937` B-Independent 160M-Seed `P_0` Screen (2.40 Billion Decks)

## 1. Purpose & Fix Over `N1268`
Under `OMIT_PREV` on the short-lag-viable band `s in {9..22, 61..74}`, the previously emitted symbol `prev_c` falls below `p_t` roughly `50%` of the time, shifting the raw slot `(q[c_t] - t*s) mod 83` by `+1` and blinding Plain `P_0` screens (`N1268`). This experiment decodes exact `OMIT_PREV` indices (`p_t = r_t - (pr_t < r_t)`) completely independently of `B` (valid for **any** arbitrary unknown secret `B in S_83`), and adds C++11 `std::mt19937` (Knuth `1812433253`, FWD & BWD Fisher-Yates).

## 2. Scope & Calibration
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive.
- **PRNGs (`15` variants × `160M` seeds `0..10M` + Unix `2017-01-01..2021-10-01` = `2.40B` unique `P_0` decks):**
  - All `13` Petri/C++ LCGs from `N1268` PLUS `MT19937_BWD` and `MT19937_FWD`.
- **Layouts & shifts:** `SP0_A1`, `A0_SP26`, `ASCII-32` (`0=' ', 33..58='A'..'Z'`) × `shift_t0 in {0, 1}`.
- **Calibration:** Planted `OMIT_PM` (`the _`/`this `, `s=14`) and `OMIT_MT19937` (`there`/`those`, `s=18`) recovered `100%` (`found=True`).

## 3. Results (`135.7s` total, 24-thread Numba)
| PRNG (`160M` seeds) | Total (`F1/F2/F4`) | `F2` (`E1_SP4`) | `F4` (`NOSP_6`) | Time |
|---|---:|---:|---:|---:|
| `PM_FLOOR_BWD` | 23 | 4 | 0 | 8.95s |
| `PM_FLOOR_FWD` | 23 | 0 | 0 | 9.48s |
| `PM_ROUND_BWD` | 6 | 0 | 0 | 9.40s |
| `PM_MOD_BWD` | 12 | 2 | 0 | 9.09s |
| `PM_MOD_FWD` | 13 | 0 | 0 | 8.91s |
| `MSVC_BWD` | 15 | 1 | 0 | 7.14s |
| `MSVC_FWD` | 23 | 5 | 0 | 6.22s |
| `MSVC12_BWD` | 15 | 1 | 0 | 7.01s |
| `MSVC12_FWD` | 23 | 5 | 0 | 6.38s |
| `GLIBC_BWD` | 25 | 1 | 0 | 6.92s |
| `GLIBC_FWD` | 15 | 3 | 0 | 6.72s |
| `MINSTD_BWD` | 19 | 3 | 0 | 8.05s |
| `MINSTD_FWD` | 20 | 3 | 0 | 7.87s |
| `MT19937_BWD` | 7 | 0 | 0 | 16.43s |
| `MT19937_FWD` | 15 | 2 | 0 | 16.45s |
| **Total (`2.40B` `P_0` decks)** | **254** | **30** | **0** | **135.7s** |

- **Direct inspection of all `5` double-space `F2` candidates:** `PM_FLOOR_BWD 1552936687` (`set_d`/`send_`, `s=47`), `MSVC_FWD 1529442606` & `MSVC12_FWD 1529442594` (`tue_`/`tuli_`, `s=66`), `GLIBC_BWD 1582677957` (`han_`/`half_`, mixed Finnish/English), `MINSTD_BWD 1613080300` (`ole_`/`olis_`, truncated Finnish). **`0` coherent opening word pairs.**
