# B-Independent PRE-STEP ("Step First, Emit Second") `P_0` Opening Screen (`2.24B` Decks, `14` PRNGs)

- **Ledger ID:** `N1306`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_prestep.py` (24-thread Numba).

## Motivation & Model

Closes the **PRE-STEP (`P_{t+1} = P_t o U(p_t); ct_t = P_{t+1}[p_t]`)** blind spot of ALL prior `53.7B+` `B`-independent `P_0` screens (`N1268`–`N1305`). Under PRE-STEP, when `p_t = SPACE`, `B` executes *before* emitting the space ciphertext symbol — so `E1[4]=SP` and `W2[5]=SP` depend on `B` and broke every prior space-pinned filter (`F1`/`F2`/`F3`/`W2_SP3`/`W2_SP4`/`E1_SP5`).

Here we use **ONLY strictly pre-space letters (`pos 1..4`)** — zero space ciphertext symbols, 100% independent of ANY arbitrary unknown `B in S_83`:
- **Case A (`E1` 3-let + `W2` 4+let):** `E1[1..3]` in `t3` AND `W2[1..4]` in `t4p` (`harc <= 22`).
- **Case B (`W2` 3-let + `E1` 4+let):** `W2[1..3]` in `t3` AND `E1[1..4]` in `t4p` (`harc <= 22`).
- **Case C (`E1` 4-let + `W2` 4+let):** `E1[1..4]` in `t4` AND `W2[1..4]` in `t4p` (`harc <= 28`).

Checks BOTH **Plain `R^s`** (`s in 1..82`) AND **exact `OMIT_PREV R^s`** (`22` lag-viable strides `s in {9..19, 64..74}`), across `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`) and `k1 in {1, 2}` (pos 0 not stepping vs stepping by `R^s`).

## Planted Calibration

- `PM_FLR_BWD`, `seed=1600000888`, **completely random secret `B in S_83`**, PRE-STEP `"1the world"` / `"2this path"` (`s=35`): **`found=True` (`code=1`, `s=35`)** (`PASS`).

## Results (`14` PRNGs × `160M` seeds = `2.24B` unique decks)

Seed range per PRNG: `0..10,000,000` + Unix `2017-01-01..2021-10-01` (`1,483,228,800..1,633,228,800`).

| PRNG | Decks | Raw Hits | `harc <= 18` | Wall Time |
|---|---:|---:|---:|---:|
| `PM_FLR_BWD` | 160M | 1 | 0 | 17.79s |
| `PM_FLR_FWD` | 160M | 3 | 0 | 18.52s |
| `PM_MOD_BWD` | 160M | 0 | 0 | 19.47s |
| `MSVC_BWD` | 160M | 3 | 0 | 17.55s |
| `MSVC_FWD` | 160M | 2 | 1 (`now/note`, `harc=18`) | 16.94s |
| `MSVC12_BWD` | 160M | 3 | 0 | 14.73s |
| `GLIBC_BWD` | 160M | 3 | 0 | 18.63s |
| `MINSTD_BWD` | 160M | 2 | 0 | 18.51s |
| `MT19937_MOD_BWD` | 160M | 9 | 3 (2 unique seeds) | 27.78s |
| `MT19937_MOD_FWD` | 160M | 4 | 0 | 33.14s |
| `MSVC_STL_BM_FWD` | 160M | 3 | 1 (`new/near` OMIT, `harc=16`) | 33.31s |
| `CLANG_STL_BM_BWD` | 160M | 7 | 0 | 41.80s |
| `GCC_STL_QUOT_FWD` | 160M | 4 | 0 | 39.35s |
| `GCC_STL_PAIR_FWD` | 160M | 1 | 0 | 36.92s |
| **Total** | **2.24B** | **45** | **5 (4 unique seeds)** | **354.44s** |

- All `4` unique low-`harc` seeds inspected:
  - `MSVC_FWD 1555674006 Plain`: `E1=now[39]zr`, `W2=note[55]m`, `pos0=[17,21,24,26,27,29,33,34,35]` (non-contiguous random slots).
  - `MT_MOD_BWD 1515017309 Plain`: `E1=hopeb[64]`, `W2=how[37][68][52]`, `pos0=[35..50]`.
  - `MT_MOD_BWD 1530111752 OMIT`: `E1=elseh[73]`, `W2=elam[46]w`, `pos0=[18..36]`.
  - `MSVC_STL_BM_FWD 1535418908 OMIT`: `E1=newuq[45]`, `W2=near[-15][38]`, `pos0=[1..17]` (misaligned with `ASCII-32` digits `16..25`).
- **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** PRE-STEP (`P_{t+1} = P_t o U(p_t); ct_t = P_{t+1}[p_t]`), `14` PRNGs (Petri/C++/exact STL `std::shuffle`) × `160M` seeds = `2.24B` decks, arbitrary unknown `B in S_83`, Plain & `OMIT_PREV` `R^s`, `3` layouts, `k1 in {1, 2}`, `pos 0` header arc `<= 22/28`.
- **Revisit condition:** Reopen only for `2`-letter first words under PRE-STEP, `harc > 28` (non-clustered `pos 0`), `U_digit = R^c` (`c not in {0, s}`), or unsearched PRNGs/seeds.
