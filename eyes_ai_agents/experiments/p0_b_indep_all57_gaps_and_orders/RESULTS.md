# B-Independent `P_0` Screen Across All `57` Non-Adjacent `(SP, a..z)` Gaps & `4` Non-Alphabetical Letter Orders

- **Ledger ID:** `N1307`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_all57_gaps_and_orders.py` (24-thread Numba).

## Motivation & Model

Closes TWO alphabet-layout blind spots of prior `57.2B+` `B`-independent `P_0` screens (`N1268`–`N1306`), completely independent of `B` (valid for ANY arbitrary unknown secret `B in S_83`):
1. **All `57` non-adjacent `(SP=0, a..z = G..G+25)` gaps (`G in 1..57`):** covers `" 0123456789abc..."` (`G=11`), `" ABC...abc..."` (`G=27`), `ASCII-32` (`G=33`), `" 0123456789ABC...abc..."` (`G=37`), `"abc...0123456789 "` (`G=47`), `"abc... "` (`G=57`), and every other contiguous placement of `a..z` relative to `SP=0`.
2. **Four non-alphabetical letter orderings (`SP=0` & `SP=26`, `sh in {0, 1}`):** `QWERTY`, `ETAOIN`, `REV_ZA` (`z..a`), and `VOWELS1` (`aeiou` first).

## Planted Calibrations

- `PM_FLR_BWD`, `seed=1600000555`, `G=37` (`SP=0, 0..9=1..10, A..Z=11..36, a..z=37..62`): **`gap37=True`** (`PASS`).
- `PM_FLR_BWD`, `seed=1600000555`, `QWERTY` (`SP=0, qwerty...=1..26`): **`qwerty=True`** (`PASS`).

## Results (`14` PRNGs × `160M` seeds = `2.24B` decks = `127.7B` `(deck, gap)` + `17.9B` `(deck, order)` pairs)

Seed range per PRNG: `0..10,000,000` + Unix `2017-01-01..2021-10-01` (`1,483,228,800..1,633,228,800`).

| PRNG | Decks | Raw Hits | `harc <= 20` | Wall Time |
|---|---:|---:|---:|---:|
| `PM_FLR_BWD` | 160M | 31 | 0 | 12.40s |
| `PM_FLR_FWD` | 160M | 34 | 0 | 11.72s |
| `PM_MOD_BWD` | 160M | 23 | 0 | 12.17s |
| `MSVC_BWD` | 160M | 20 | 0 | 9.11s |
| `MSVC_FWD` | 160M | 21 | 0 | 7.71s |
| `MSVC12_BWD` | 160M | 20 | 0 | 8.69s |
| `GLIBC_BWD` | 160M | 26 | 0 | 8.38s |
| `MINSTD_BWD` | 160M | 40 | 0 | 11.01s |
| `MT19937_MOD_BWD` | 160M | 18 | 0 | 21.37s |
| `MT19937_MOD_FWD` | 160M | 36 | 0 | 17.39s |
| `MSVC_STL_BM_FWD` | 160M | 30 | 0 | 19.03s |
| `CLANG_STL_BM_BWD` | 160M | 28 | 0 | 24.10s |
| `GCC_STL_QUOT_FWD` | 160M | 24 | 0 | 24.66s |
| `GCC_STL_PAIR_FWD` | 160M | 23 | 0 | 30.44s |
| **Total** | **2.24B** | **374** | **0** | **218.20s** |

- **`0` hits with `harc <= 20`** across all `2.24B` decks (all `374` hits have random header arcs `harc = 43..68` and out-of-alphabet post-word symbols). **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** Plain `R^s` openings (`pos 1..5`, first space at `pos 4..5`), all `57` relative gaps `G in 1..57` (`SP=0, a..z=G..G+25`) + `4` non-alphabetical orders (`QWERTY`, `ETAOIN`, `REV_ZA`, `VOWELS1`), `14` PRNGs × `160M` seeds = `2.24B` decks, arbitrary unknown `B in S_83`.
- **Revisit condition:** Reopen only for `OMIT_PREV` non-adjacent gaps/orders, keyword-mixed `P_0` alphabets, or unsearched PRNGs/seeds.
