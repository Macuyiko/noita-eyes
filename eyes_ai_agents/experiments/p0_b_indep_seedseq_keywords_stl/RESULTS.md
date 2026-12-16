# Keyword-Seeded C++ `std::seed_seq` & 8-Hash Exact STL `std::shuffle` B-Independent `P_0` Screen

- **Ledger ID:** `N1310`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_seedseq_keywords_stl.py` (24-thread Numba).

## Motivation & Model

Closes the string-seeding blind spot of `N1296` (which tested string hashes only under raw-modulo `mt() % (i+1)`) and `N1305` (which tested integer/timestamp seeds under exact STL `std::shuffle`):
1. **Official ISO C++11 `std::seed_seq::generate()`** (`[rand.util.seedseq]`) into `std::mt19937` for `6,763` curated Noita / Finnish / Alchemical / Kalevala / Emerald Tablet keywords, phrases, dates, and compound pairs (both char-by-char `seed_seq(s.begin(), s.end())` and 8-word `SHA-256` `seed_seq` = `13,526` sequences) × `6` MT19937 shuffle modes (`MSVC_BITMASK_FWD`, `CLANG_BITMASK_BWD`, `GCC_QUOT_FWD`, `GCC_PAIRED_FWD`, `MOD_BWD`, `MOD_FWD`) = `81,156` decks.
2. **8 cryptographic & non-cryptographic 32-bit string hashes** (`SHA-256 LE/BE`, `MD5 LE/BE`, `FNV-1a`, `DJB2`, `SDBM`, `CRC32` = `54,103` unique 32-bit seeds) × all `8` exact C++ STL `std::shuffle` modes (`6` `mt19937` + `GCC`/`Clang` `default_random_engine`) = `432,824` decks.

Completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`), checking standard + symmetric (Plain & `OMIT_PREV`) AND all-83-offset (`U_digit = R^c` + arbitrary alphabet offset).

## Planted Calibration

- `std::seed_seq("noita")` + `MSVC_MT_BITMASK_FWD`: **`std_sym=True`, `all83=True`** (`PASS`).

## Results

| Part | Unique Decks | `std_sym` Raw | `all83` Raw | `all83 harc <= 20` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `PART 1 std::seed_seq` (`13,526` seqs × `6` STL) | 81,156 | 0 | 0 | 0 | 0.15s |
| `PART 2 8-HASH x 8-STL` (`54,103` hashes × `8` STL) | 432,824 | 1 (`MD5_LE:Moon2022` `code=21`) | 4 | 0 | 3.13s |
| **Total** | **513,980** | **1 (2-let noise)** | **4** | **0** | **3.28s** |

- **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** Listed `6,763`-keyword Noita/Finnish/Alchemical dictionary under exact C++11 `std::seed_seq` and 8 string hashes × exact MSVC/GCC/Clang `std::shuffle`, Plain & `OMIT_PREV` `R^s`, arbitrary unknown `B in S_83`.
- **Revisit condition:** Reopen only for an unsearched external passphrase/dictionary or non-`R^s` opening step.
