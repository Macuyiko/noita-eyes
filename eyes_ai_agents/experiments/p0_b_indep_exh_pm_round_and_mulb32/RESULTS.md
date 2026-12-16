# 100% Exhaustive Pre-2014 Petri `poro` `PM_ROUND` (`2^31 - 2` BWD/FWD) & `Mulberry32` (`2^32` BWD) `B`-Independent `P_0` Screen (`8.59B` Decks)

- **Ledger ID:** `N1320`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_exh_pm_round_and_mulb32.py` (24-thread Numba).

## Model & Scope

100.0000% exhaustive state-space scan (`8.590B` unique decks total), completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`), covering BOTH standard (`F2`, `F4`) AND symmetric (`W2_SP3`, `W2_SP4`, `E1_SP5`) openings, BOTH Plain & exact `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), and `shift_t0 in {0, 1}`:
1. **Pre-2014 Petri `poro` Park-Miller `16807` `ROUND` bug** (`int(st * 4.656612875e-10 * i + 0.5)`) across ALL $2^{31} - 2 = 2,147,483,646$ non-zero states in BOTH `BWD` and `FWD` (`4.295B` decks).
2. **`Mulberry32`** across ALL $2^{32} = 4,294,967,296$ states in `BWD` (`4.295B` decks).

## Planted Calibrations

- High 31-bit state `PM_ROUND_BWD st=1911223344`: **`found=True`** (`PASS`).
- High 32-bit state `MULB32_BWD st=3911223344`: **`found=True`** (`PASS`).

## Results

| Engine | Exhaustive States | Strong Raw Hits | `F4/E1_SP5/W2_SP4` | `harc <= 20` | Wall Time |
|---|---:|---:|---:|---:|---:|
| `PM_ROUND_BWD` | 2,147,483,646 (`100%`) | 30 | 13 | **0** | 168.29s |
| `PM_ROUND_FWD` | 2,147,483,646 (`100%`) | 30 | 9 | **0** | 160.73s |
| `MULB32_BWD` | 4,294,967,296 (`100%`) | 53 | 23 | **0** | 295.21s |
| **Total** | **8,589,934,588 (`100%`)** | **113** | **45** | **0** | **624.23s** |

- **`0` hits with `harc <= 20`** across all `8.590B` exhaustive decks (all `113` strong raw hits have random `pos 0` headers `harc = 43..66` and out-of-alphabet post-word symbols). **`0` coherent openings.**
- Cumulative `B`-independent `P_0` coverage across `N1268`–`N1320` now exceeds **`75.0 BILLION` unique decks**, including **100.0000% exhaustive state spaces** of `PM16807` (floor, mod, round), `MSVC rand()` / `CFastRandom`, `glibc`, `std::minstd_rand 48271` (mod, floor), `GCC`/`Clang` `std::default_random_engine (16807)`, `xorshift32`, and `Mulberry32` (BWD).

## Scope & Revisit Condition

- **Scope:** 100% of all `2^31 - 2` `PM_ROUND` (BWD/FWD) states and `2^32` `Mulberry32` (BWD) states, Plain & `OMIT_PREV` `R^s`, `3` layouts, `sh in {0, 1}`, arbitrary unknown `B in S_83`.
- **Revisit condition:** Reopen only for `Mulberry32` FWD over full `2^32`, PRE-STEP, non-`R^s` opening steps, or non-standard alphabets.
