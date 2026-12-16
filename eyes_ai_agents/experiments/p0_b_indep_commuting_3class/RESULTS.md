# B-Independent Commuting 3-Class XGAK `P_0` Screen (`15.2 TRILLION` `(P_0, s_c, s_v)` Triples)

- **Ledger ID:** `N1317`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `p0_b_indep_commuting_3class.py` (24-thread Numba).

## Motivation & Model

All prior `59.4B+` `B`-independent `P_0` screens (`N1268`–`N1310`) assumed a single stride $R^s$ on all letters before the first space. Here we test **Commuting 3-Class XGAK** (`consonants -> R^{s_c}`, `VOWELS_5 {a,e,i,o,u} -> R^{s_v}`, `space -> ANY completely arbitrary unknown secret B in S_83`) simultaneously across **all `6,806` uncoupled distinct `(s_c, s_v)` pairs in $\mathbb{Z}_{83}^2$** AND **all `83` cyclic `pos 0` digit shifts $U_{\text{digit}} = R^c$ (`C in 0..82`)** in closed form (`O(1)` per mixed vowel/consonant 3-letter opening word in `WORDS_3`, `66` words, checking `E1[4]=SP` and `W2[4]=SP` + `W2[3..5]`/`E1[3..5]` in `t4`/`t5`, across `SP0_A1`, `A0_SP26`, `ASCII-32`).

## Planted Calibration

- `PM_FLR_BWD`, `seed=1600000999`, uncoupled `s_c = 13`, `s_v = 47`, `U_digit = R^{29}` (`C=29`), **completely random secret `B in S_83`**: **`found=True`** (`PASS`).

## Results (`14` PRNGs × `160M` seeds = `2.24B` decks = `15.2 TRILLION` `(P_0, s_c, s_v)` triples)

Seed range per PRNG: `0..10,000,000` + Unix `2017-01-01..2021-10-01` (`1,483,228,800..1,633,228,800`).

| PRNG | Decks | `(P_0, s_c, s_v)` Triples | Raw Hits | `sh=0` | `harc <= 18` | Wall Time |
|---|---:|---:|---:|---:|---:|---:|
| `PM_FLR_BWD` | 160M | 1.09T | 273 | 143 | 0 | 21.55s |
| `PM_FLR_FWD` | 160M | 1.09T | 245 | 146 | 1 (`1604617942`) | 20.30s |
| `PM_MOD_BWD` | 160M | 1.09T | 272 | 154 | 0 | 19.12s |
| `MSVC_BWD` | 160M | 1.09T | 265 | 147 | 0 | 31.02s |
| `MSVC_FWD` | 160M | 1.09T | 299 | 166 | 0 | 31.93s |
| `MSVC12_BWD` | 160M | 1.09T | 265 | 147 | 0 | 31.25s |
| `GLIBC_BWD` | 160M | 1.09T | 273 | 149 | 0 | 30.83s |
| `MINSTD_BWD` | 160M | 1.09T | 282 | 147 | 0 | 31.63s |
| `MT19937_MOD_BWD` | 160M | 1.09T | 218 | 119 | 0 | 36.97s |
| `MT19937_MOD_FWD` | 160M | 1.09T | 249 | 152 | 0 | 30.13s |
| `MSVC_STL_BM_FWD` | 160M | 1.09T | 249 | 132 | 0 | 60.88s |
| `CLANG_STL_BM_BWD` | 160M | 1.09T | 271 | 156 | 0 | 71.41s |
| `GCC_STL_QUOT_FWD` | 160M | 1.09T | 253 | 138 | 0 | 39.70s |
| `GCC_STL_PAIR_FWD` | 160M | 1.09T | 259 | 141 | 0 | 31.50s |
| **Total** | **2.24B** | **15.2T** | **3,673** | **2,039** | **1 (refuted)** | **488.23s** |

- Single `harc <= 18` hit (`PM_FLR_FWD 1604617942`, `C=25, s_c=5, s_v=11, harc=18`) inspected: `E1=see_`, `W2=seldo[40]`, `W3=seldo[34]`, `E3=seldo[38]` (all 3 out-of-alphabet at `pos 6`, random `pos 0` slots `[59,60,61,67,69,70,73,76,77]`). **`0` coherent openings.**

## Scope & Revisit Condition

- **Scope:** Commuting 3-Class XGAK (`VOWELS_5` -> `R^{s_v}`, consonants -> `R^{s_c}`, arbitrary unknown `B in S_83`), all `6,806` uncoupled `(s_c, s_v)` pairs, `C in 0..82`, `E1[4]=SP` or `W2[4]=SP`, `14` PRNGs × `160M` seeds = `15.2T` triples.
- **Revisit condition:** Reopen only for `OMIT_PREV` commuting 3-Class, non-3-letter first words (`2` or `4+` letters on both branches), other letter partitions, or unsearched PRNG seeds.
