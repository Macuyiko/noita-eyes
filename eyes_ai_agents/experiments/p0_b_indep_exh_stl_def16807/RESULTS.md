# 100% Exhaustive `2^31 - 2` `GCC` & `Clang` `std::default_random_engine` (`minstd_rand0 16807`) `B`-Independent `P_0` Screen (`4.29B` Decks)

- **Ledger ID:** `N1318`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_exh_stl_def16807.py` (24-thread Numba).

## Model & Scope

100.0000% exhaustive state-space scan of ALL $2^{31} - 2 = 2,147,483,646$ non-zero states (covering every integer seed, timestamp, string hash, and warm-up count) of the two exact C++ STL `std::default_random_engine` (`std::minstd_rand0 16807`) `std::shuffle` algorithms (`4.295B` unique decks total), completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`):
1. `GCC_DEF16807_QUOT_FWD`: GCC `libstdc++` quotient rejection `u // (2147483646 // (i+1))`, forward `i=1..82`.
2. `CLANG_DEF16807_BM_BWD`: Clang `libc++` bitmask rejection `(u & mask) <= i`, backward `i=82..1`.

Covers BOTH standard (`F2`, `F4`) AND symmetric (`W2_SP3`, `W2_SP4`, `E1_SP5`) openings, BOTH Plain & exact `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), and `shift_t0 in {0, 1}`.

## Planted Calibration

- High 31-bit state `st = 1987654321`, `GCC_DEF16807_QUOT_FWD`: **`found=True`** (`PASS`).

## Results

| Engine | Exhaustive States | Strong Raw Hits | `F4/E1_SP5/W2_SP4` | `harc <= 22` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `GCC_DEF16807_QUOT_FWD` | 2,147,483,646 (`100%`) | 31 | 13 | 1 (`ooe_/oo`, `harc=20`) | 172.17s |
| `CLANG_DEF16807_BM_BWD` | 2,147,483,646 (`100%`) | 35 | 17 | 2 (`1` unique `and_/an_`, `harc=22`) | 227.82s |
| **Total** | **4,294,967,292 (`100%`)** | **66** | **30** | **3 (all noise)** | **399.99s** |

- All hits inspected -> random `pos 0` headers (`harc = 54..64`) or out-of-alphabet post-word symbols (`ooe_[55][75]/oo[27]g`, `and_[71][54]/an_a[63][32]`). **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** 100% of all `2^31 - 2` states of GCC & Clang `std::default_random_engine` (`minstd_rand0 16807`) `std::shuffle`, Plain & `OMIT_PREV` `R^s`, `3` layouts, `sh in {0, 1}`, arbitrary unknown `B in S_83`.
- **Revisit condition:** Reopen only if `pos 0` steps by non-`R^s` `U_digit`, non-`R^s` opening step, PRE-STEP, or non-standard alphabets over full `2^31 - 2`.
