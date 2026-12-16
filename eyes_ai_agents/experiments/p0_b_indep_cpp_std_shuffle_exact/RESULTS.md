# Exact C++11/14/17/20 STL `std::shuffle` (`MSVC`, `GCC`, `Clang`) B-Independent `P_0` Screen

- **Ledger ID:** `N1305`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_cpp_std_shuffle_exact.py` (24-thread Numba).

## Motivation & Model

Prior `std::mt19937` `P_0` screens (`N1270`, `N1296`) used raw modulo `mt() % (i + 1)`, which does NOT match the `std::uniform_int_distribution` / `_Rng_from_urng` draw algorithms actually compiled into C++11/14/17/20 `std::shuffle` by MSVC, GCC `libstdc++`, or Clang `libc++`. Here we implement all 8 exact STL `std::shuffle` variants (`160M` seeds each = `1.28B` unique decks), 100% independent of `B`, checking BOTH standard (`F2`, `F4`) + symmetric (`W2_SP3`, `W2_SP4`, `E1_SP5`) openings (Plain & `OMIT_PREV`, `3` layouts, `sh in {0, 1}`) AND all `83` cyclic offsets (`U_digit = R^c` + arbitrary alphabet offset `off in 0..82` = `106.2B` deck-offsets):
0. `MSVC_MT_BITMASK_FWD`: `std::mt19937` + bitmask rejection `(r & mask) <= i`, forward `i=1..82`.
1. `CLANG_MT_BITMASK_BWD`: `std::mt19937` + bitmask rejection `(r & mask) <= i`, backward `i=82..1`.
2. `GCC_MT_QUOT_FWD`: `std::mt19937` + quotient rejection `r // (2^32 // (i+1))`, forward `i=1..82`.
3. `GCC_MT_PAIRED_FWD`: `std::mt19937` + GCC 8+ `libstdc++` paired `(i, i+1)` draw, forward `i=1..82`.
4. `MT_FLOAT_BWD`: `std::mt19937` + Lemire/float scale `(r * (i+1)) >> 32`, backward `i=82..1`.
5. `MT_FLOAT_FWD`: `std::mt19937` + Lemire/float scale `(r * (i+1)) >> 32`, forward `i=1..82`.
6. `GCC_DEF16807_QUOT_FWD`: GCC `std::default_random_engine` (`minstd_rand0 16807`) + quotient rejection, forward `i=1..82`.
7. `CLANG_DEF16807_BM_BWD`: Clang `std::default_random_engine` (`minstd_rand0 16807`) + bitmask rejection, backward `i=82..1`.

## Planted Calibrations

- `MSVC_MT_BITMASK_FWD 1600000111`: **`std_sym=True`, `all83=True`** (`PASS`).
- `GCC_MT_QUOT_FWD 1600000222`: **`std_sym=True`, `all83=True`** (`PASS`).

## Results (`8` STL modes × `160M` seeds = `1.28B` unique decks)

Seed range per mode: `0..10,000,000` + Unix `2017-01-01..2021-10-01` (`1,483,228,800..1,633,228,800`).

| STL Mode | Decks | `std_sym` Raw | `all83` Raw | `all83 harc <= 18` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `MSVC_MT_BITMASK_FWD` | 160M | 761 | 724 | 1 (`too_/to_`, `harc=18`) | 44.26s |
| `CLANG_MT_BITMASK_BWD` | 160M | 757 | 647 | 1 (`not_/no_`, `harc=18`) | 42.24s |
| `GCC_MT_QUOT_FWD` | 160M | 816 | 676 | 0 | 38.33s |
| `GCC_MT_PAIRED_FWD` | 160M | 751 | 704 | 0 | 40.31s |
| `MT_FLOAT_BWD` | 160M | 760 | 708 | 0 | 33.20s |
| `MT_FLOAT_FWD` | 160M | 816 | 676 | 0 | 38.76s |
| `GCC_DEF16807_QUOT_FWD` | 160M | 817 | 653 | 0 | 23.19s |
| `CLANG_DEF16807_BM_BWD` | 160M | 706 | 675 | 0 | 32.00s |
| **Total** | **1.28B** | **6,184** | **5,463** | **2 (both noise)** | **292.28s** |

- All hits match random Poisson background for 2-letter/3-letter `code=21/121` openings with random headers (`harc = 38..67`) or out-of-alphabet post-word symbols (`too_[12][46]/to_[24][18]g`, `not_[31][44]/no_[3]y[12]`). **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** Exact MSVC/GCC/Clang `std::shuffle` (`mt19937` & `minstd_rand0`) across `160M` integer seeds (`1.28B` decks, `106.2B` deck-offsets), arbitrary unknown `B in S_83`, Plain & `OMIT_PREV` `R^s`.
- **Revisit condition:** Reopen only for `std::mt19937_64`, multi-word `std::seed_seq`, PRE-STEP (`step first, emit second`), or unsearched string/timestamp seeds.
