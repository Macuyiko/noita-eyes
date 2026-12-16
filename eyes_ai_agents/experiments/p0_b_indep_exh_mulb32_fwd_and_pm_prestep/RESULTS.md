# 100% Exhaustive `Mulberry32 FWD` (`2^32`) & Petri `PM16807` PRE-STEP (`2^31 - 2` BWD/FWD) `B`-Independent `P_0` Screen (`8.59B` Decks)

- **Ledger ID:** `N1323`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_exh_mulb32_fwd_and_pm_prestep.py` (24-thread Numba).

## Model & Scope

100.0000% exhaustive state-space scan (`8.590B` unique decks total), completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`):
1. **`Mulberry32 FWD` (`i=1..82`, `2^32 = 4,294,967,296` states):** standard + symmetric openings, Plain & exact `OMIT_PREV` `R^s`, `3` layouts, `sh in {0, 1}` — closing `N1320`'s exact revisit condition (`100%` of both `Mulberry32 BWD` & `FWD` = `8.59B` decks now exhausted!).
2. **Petri Noita `Park-Miller 16807` float-floor (`BWD` & `FWD`, `2 x (2^31 - 2) = 4,294,967,292` states) under PRE-STEP** (`P_{t+1} = P_t o U(p_t); ct_t = P_{t+1}[p_t]`), using strictly pre-space letters `pos 1..4` only (zero space ciphertext symbols, Plain & exact `OMIT_PREV` `R^s`, `3` layouts, `k1 in {1, 2}`) — closing `N1306`'s exhaustiveness gap on Petri's #1 Noita PRNG.

## Planted Calibrations

- High 32-bit state `MULB32_FWD st=3888777666`: **`mulb_fwd=True`** (`PASS`).
- High 31-bit state `PM_FLR_BWD` PRE-STEP `st=1999888777`: **`pm_prestep=True`** (`PASS`).

## Results

| Engine / Mode | Exhaustive States | Raw/Strong Hits | Low-`harc` | Wall Time |
|---|---:|---:|---:|---:|
| `MULB32_FWD` (Post-step std+sym) | 4,294,967,296 (`100%`) | 70 strong (`29` F4/E1_SP5/W2_SP4) | **0** (`harc <= 20`) | 287.42s |
| `PM_FLR_BWD_PRE` (PRE-STEP) | 2,147,483,646 (`100%`) | 42 (`harc <= 22/28`) | 1 (`harc=15`, `wasu/watc` noise) | 270.54s |
| `PM_FLR_FWD_PRE` (PRE-STEP) | 2,147,483,646 (`100%`) | 34 (`harc <= 22/28`) | **0** (`harc <= 16`) | 229.01s |
| **Total** | **8,589,934,588 (`100%`)** | **146** | **1 (noise)** | **786.97s** |

- Single `PM_FLR_BWD_PRE` low-`harc` hit (`st=128377128`, `code=1`, `lay=2`, `harc=15`): `E1=wasu[54]`, `W2=watc[27]`, `pos0=[29,30,31,33,37,39,41,42,44]` (misaligned with `ASCII-32` digits `16..25` and non-word continuations). **`0` coherent openings.**
- Cumulative `B`-independent `P_0` coverage across `N1268`–`N1323` now exceeds **`83.6 BILLION` unique decks**.

## Scope & Revisit Condition

- **Scope:** 100% of `2^32` `Mulberry32 FWD` (post-step) and 100% of `2^31 - 2` `PM16807` float-floor (PRE-STEP BWD/FWD), Plain & `OMIT_PREV` `R^s`, `3` layouts, arbitrary unknown `B in S_83`.
- **Revisit condition:** Reopen only for `MSVC`/`glibc`/`xorshift32` exhaustive PRE-STEP, `U_digit = R^c` (`c not in {0, s}`) over full 32-bit state spaces, or non-`R^s` opening steps.
