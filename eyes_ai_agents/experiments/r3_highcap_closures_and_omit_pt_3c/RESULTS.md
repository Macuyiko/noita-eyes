# N1571: `3-Class` `OMIT_PREV_PLAINTEXT` (Shift-Down `-1`), `3-Class` Unbounded Word-Length (`max_wlen=0`), & `3M`/`5M`-Cap Closures (`CAT43_ZFREE_NOE1_5M` `100%` Closed!)

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + W1[63:93)`):
  1. **Part 1 — `3-Class` `OMIT_PREV_PLAINTEXT` (Shift-Down `-1`: `y_t = p_t` if `p_t < p_{t-1}` else `p_t - 1`, exact post-space vs post-letter class masks; bracketed `d=0,3,8`, `n_sp<=2` in `privE`, `cap=500,000`):** `5` contiguous `3-Class` partitions (`VFIRST [1..5]`, `VLAST [22..26]`, `ALPH [1..13]`, `FIRST8 [1..8]`, `LAST8 [19..26]`) x `TOP8 B x 6 rels x 28s` = `6,720` rules.
  2. **Part 2 — `3-Class` Unbounded Word-Length (`max_wlen=0`, allowing `13..35+`-letter Finnish/English compound words in `3-Class`, `cap=500,000`):** `VOWELS_5`, `ALPH_HALVES`, `EVEN_ODD`, `ETAOIN6` x `TOP8 B x 6 rels x 28s` = `5,376` rules.
  3. **Part 3 — High-Cap Closures:**
     - `CAT43_ZFREE_NOE1_5M` (`N1563`: ZERO `max_wlen`, ZERO `no_adj`, AND ZERO `E1==W1` synchronization; `43 B x 32s = 1,376` rules, `cap=5,000,000`).
     - `3C_V5_K38..41_3M` (`N1567`: maximal zero-repeat `K=38..41` `3-Class VOWELS_5`; `960` rules, `cap=3,000,000`).
- **Script:** `r3_highcap_closures_and_omit_pt_3c.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`2/2` PASS, incl. Dual Proof)
- `CALIB1 3C_VFIRST OMITPT` (`'a'` right after Space in `H5` -> `y=0` as Vowel): `status=1`
- `CALIB2 3C_V5 UNB 16-LET` (`16`-letter compound word in `H5`): `old(wlen=12)=0`, `new(wlen=0)=1`

## Results (`14,432` rules, `898.4s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3C_OMITPT_VFIRST` | 1,344 | 1,344 | 100.00% | 0 | 0 | 21.2s |
| `3C_OMITPT_VLAST` | 1,344 | 1,344 | 100.00% | 0 | 0 | 14.5s |
| `3C_OMITPT_ALPH` | 1,344 | 1,343 | 99.93% | 0 | 1 | 19.4s |
| `3C_OMITPT_FIRST8` | 1,344 | 1,344 | 100.00% | 0 | 0 | 18.0s |
| `3C_OMITPT_LAST8` | 1,344 | 1,344 | 100.00% | 0 | 0 | 18.3s |
| `3C_UNB0_V5` (`wlen=0`) | 1,344 | 1,344 | 100.00% | 0 | 0 | 18.0s |
| `3C_UNB0_ALPH` (`wlen=0`) | 1,344 | 1,343 | 99.93% | 0 | 1 | 18.3s |
| `3C_UNB0_EVEN` (`wlen=0`) | 1,344 | 1,344 | 100.00% | 0 | 0 | 19.6s |
| `3C_UNB0_ETAO` (`wlen=0`) | 1,344 | 1,344 | 100.00% | 0 | 0 | 22.8s |
| `CAT43_ZFREE_NOE1_5M` (`cap=5M`) | 1,376 | 1,376 | 100.00% | 0 | 0 | 423.4s |
| `3C_V5_K38_3M` (`cap=3M`) | 384 | 382 | 99.48% | 0 | 2 | 98.5s |
| `3C_V5_K39_3M` (`cap=3M`) | 288 | 270 | 93.75% | 0 | 18 | 51.4s |
| `3C_V5_K40_3M` (`cap=3M`) | 192 | 178 | 92.71% | 0 | 14 | 61.7s |
| `3C_V5_K41_3M` (`cap=3M`) | 96 | 82 | 85.42% | 0 | 14 | 42.7s |
| **TOTAL** | **14,432** | **14,382** | **99.6535%** | **0** | **50** | **898.4s** |

## Scope & Interpretation
- **Observed:** `14,382/14,432` (`99.6535%`) exact `NO`, `0` `SAT`, `50` `CAP` (`UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.0000%` (`1,376/1,376`) of `CAT43_ZFREE_NOE1` (ZERO `max_wlen`, ZERO `no_adj`, AND ZERO `E1==W1` sync — closing all `480` prior `N1563` CAPs!), `6,719/6,720` (`99.985%`) of contiguous `3-Class` `OMIT_PREV_PLAINTEXT`, `5,375/5,376` (`99.981%`) of `3-Class` unbounded word-length (`max_wlen=0`), and `912/960` (`95.00%`) of `3C_V5_K38..41` (closing `237/285` prior `N1567` CAPs).
- **Revisit conditions:** Arbitrary unstructured `B`, unbracketed `3-Class` `max_wlen=0`, or remaining `50` `CAP`s.
