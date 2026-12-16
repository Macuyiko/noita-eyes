# N1268: B-Independent 160M-Seed PRNG P_0 Opening Screen (2.08 Billion Unique Decks)

## 1. Purpose & Key Advantage
Every prior PRNG timestamp sweep (`N1246`, `N1251`, `N1256`, `N1265`, `1.27T` triples) assumed both `P_0` and `B` were generated sequentially by the same PRNG stream. Here we drop **all assumptions on `B`** (`B` may be any completely unknown secret permutation in `S_83`) by exploiting the fact that before the first space fires, positions `1..5` (and `6` if no space in `1..5`) depend **exclusively on `(P_0, s)`**:
- Pos `1`: all 9 panels = `66`
- Pos `2`: all 9 panels = `5`
- Pos `3`: `E1/W1/E2 = 48`, `W2..E5 = 49`
- Pos `4`: `E1/W1/E2 = 62`, `W2..E5 = 75`
- Pos `5`: `E1/W1/E2 = 13`, `W2..E5 = 54`
- Pos `6`: `E1/W1/E2 = 75`, `W2 = 69`, `W3 = 23`, `E3..E5 = 2`

## 2. Scope & Calibration
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive.
- **PRNGs (`13` Petri/C++ variants × `160M` seeds = `2.08B` unique `P_0` decks):**
  - Seeds: `0..10,000,000` + Unix timestamps `2017-01-01..2021-10-01` (`1483228800..1633228800`).
  - `PM_FLOOR_BWD`, `PM_FLOOR_FWD`, `PM_ROUND_BWD` (pre-2014 `poro` rounding bug), `PM_MOD_BWD`, `PM_MOD_FWD`, `MSVC_BWD`, `MSVC_FWD`, `MSVC12_BWD` (`seed^12`), `MSVC12_FWD`, `GLIBC_BWD`, `GLIBC_FWD`, `MINSTD_BWD` (`a=48271`), `MINSTD_FWD`.
- **Layouts & shifts:** `SP0_A1` (`0=' ', 1..26='a'..'z'`), `A0_SP26` (`0..25='a'..'z', 26=' '`), `ASCII-32` (`0=' ', 33..58='A'..'Z'`) × `shift_t0 in {0, 1}`.
- **Four exact `B`-independent filters** (English + Finnish opening word/prefix tables):
  - `F1 (W2_SP5)`: `W2[5]=54` is space (uniquely pins `s`), `W2[1..4]` in 4-letter word dict, `E1[1..4]` valid matching prefix.
  - `F2 (E1_SP4)`: `E1[4]=62` is space (uniquely pins `s`), `E1[1..3]` in 3-letter word dict, `W2[1..5]` valid matching 4–5 char word/prefix.
  - `F3 (E1_SP3)`: `E1[3]=48` is space (uniquely pins `s`), `E1[1..2]` in 2-letter word dict, `W2[1..5]` valid matching 4–5 char word/prefix.
  - `F4 (NOSP_6)`: no space in `1..5` (covers 5+-letter words & Silent Space), all `11` pos `1..6` symbols in `a..z`/space, both `E1[1..5]` and `W2[1..5]` in 5-letter prefix table.
- **Calibration:** Planted `F1+F2` (`the _`/`this `), `F3` (`in _`/`into `), and `F4` (`there`/`those`) recovered `100%` (`found=True`).

## 3. Results (`90.1s` total, 24-thread Numba)
| PRNG | Raw Hits (`F1..F4`) | `F4` (`NOSP_6`) | Common Pairs | Time |
|---|---:|---:|---:|---:|
| `PM_FLOOR_BWD` | 65 | 0 | 4 | 9.59s |
| `PM_FLOOR_FWD` | 63 | 0 | 2 | 9.03s |
| `PM_ROUND_BWD` | 54 | 0 | 5 | 8.64s |
| `PM_MOD_BWD` | 55 | 0 | 10 | 8.19s |
| `PM_MOD_FWD` | 55 | 0 | 4 | 8.45s |
| `MSVC_BWD` | 58 | 0 | 4 | 5.49s |
| `MSVC_FWD` | 54 | 0 | 9 | 5.07s |
| `MSVC12_BWD` | 58 | 0 | 4 | 4.97s |
| `MSVC12_FWD` | 54 | 0 | 9 | 4.17s |
| `GLIBC_BWD` | 61 | 0 | 6 | 4.19s |
| `GLIBC_FWD` | 60 | 0 | 2 | 3.83s |
| `MINSTD_BWD` | 56 | 0 | 8 | 5.72s |
| `MINSTD_FWD` | 61 | 0 | 6 | 7.69s |
| **Total (`2.08B` `P_0` decks)** | **754** (`F1=183, F2=25, F3=546, F4=0`) | **0** | **73** | **85.0s** |

- **Direct inspection:** `F4 (NOSP_6) = 0`. All `25` `F2` hits and all `33` `F1` hits with `len(E1) >= 3` were inspected directly: every `F2` candidate with no `W2` space at pos 5 fails `B`-independent pos 6 (`W2[6], W3[6], E3[6]` out of alphabet `[..]`), and the single `F1+F2` overlap (`PM_FLOOR_BWD 1552936687`, `E1=set_d`, `W2=send_`) is birthday-paradox noise (`0` coherent opening word pairs).
- **Conclusion:** Rules out all `2.08B` Petri/C++ PRNG-seeded `P_0` decks across all 3 standard layouts and both `shift_t0 in {0,1}` under **any** arbitrary unknown `B in S_83` (for openings in the English/Finnish prefix dictionaries).
