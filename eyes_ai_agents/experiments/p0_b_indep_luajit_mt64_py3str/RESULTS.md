# N1326 — `B`-Independent `P_0` Screen of Noita's `LuaJIT 2.0/2.1`, `C++11 std::mt19937_64`, and String-Seeded Python 3/2 / MSVC / GCC / LuaJIT (`639.3M` Decks)

## Motivation
Closes three high-value `B`-independent `P_0` blind spots (valid for ANY arbitrary unknown secret `B in S_83`):
1. **Noita's actual embedded scripting PRNG (`LuaJIT 2.0/2.1` `TW223` 4×64-bit Tausworthe LFSR)** (`math.randomseed(seed)` -> `lj_prng_u64d` BWD & FWD Fisher-Yates).
2. **`C++11/14/17/20 std::mt19937_64`** (64-bit Mersenne Twister, BWD & FWD Fisher-Yates).
3. **String-seeded `Python 3 random.seed(str)` (`SHA-512` -> `MT19937`), `Python 2 random.seed(str)` (`string_hash` 32/64-bit -> `MT19937`), `MSVC std::hash` (`FNV1a-64` -> `mt19937_64`), `GCC MurmurHash2-64A` -> `mt19937_64`, and `LuaJIT` (`CRC32` / `SHA256-32`)** across `6,820` curated Noita / Finnish / Alchemical / Emerald Tablet / English keywords & phrases (`75,020` decks, including all-83-offset `U_digit = R^c`).

## Protocol & Calibrations
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Seed Ranges:** `0..10,000,000` + Unix timestamps `2017-01-01..2021-10-01` (`159,817,600` seeds/engine). Checks Plain & exact `OMIT_PREV`, both standard strong & symmetric openings (`N1286`), all `82` strides, `shift_t0 in {0, 1}`.
- **Planted Calibrations (`100%` recovery):**
  - `LuaJIT_2.1 BWD seed=1600000042` -> **`found=True`**
  - `std::mt19937_64 BWD seed=1600000077` -> **`found=True`**
  - `Python 3 random.seed('noita')` -> **`found=True`** (`std=2, all83=1`)

## Real-Corpus Results (`639,345,420` `B`-independent decks, `48.0s`, 24-thread Numba)
| Engine / Family | Decks | Raw Hits | `harc <= 22` | Coherent Openings | Time |
|---|---:|---:|---:|---:|---:|
| `STR_KEYWORDS` (`6,820` kws × `11` string-seeded modes) | `75,020` | `0` (all83=`0`) | `0` | **`0`** | `0.74s` |
| `LUAJIT_21_BWD` (`159.8M` seeds) | `159,817,600` | `772` | `0` | **`0`** | `12.24s` |
| `LUAJIT_21_FWD` (`159.8M` seeds) | `159,817,600` | `727` | `0` | **`0`** | `9.04s` |
| `STD_MT19937_64_BWD` (`159.8M` seeds) | `159,817,600` | `849` | `0` | **`0`** | `13.92s` |
| `STD_MT19937_64_FWD` (`159.8M` seeds) | `159,817,600` | `766` | `0` | **`0`** | `12.04s` |
| **Total** | **`639,345,420`** | **`3,114`** | **`0`** | **`0`** | **`47.98s`** |

## Scope & Revisit Condition
- Excludes `LuaJIT 2.0/2.1` and `std::mt19937_64` integer/timestamp seeds (`0..10M` & `2017..2021`) plus `6,820` string-seeded Python 3/2, MSVC `FNV1a-64`, GCC `MurmurHash2`, and LuaJIT decks under `U_0 = R^s` (Plain & exact `OMIT_PREV`, contiguous `a..z` + `SP`) for ANY arbitrary unknown `B in S_83`.
- Reopen for `LuaJIT` / `mt19937_64` seeds outside `0..10M` & `2017..2021`, `LuaJIT` PRE-STEP, or non-`R^s` ordinary step `U_0`.
