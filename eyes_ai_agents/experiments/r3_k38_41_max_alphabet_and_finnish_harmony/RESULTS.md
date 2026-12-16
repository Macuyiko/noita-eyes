# N1567: Maximal Zero-Repeat Alphabets `K=38..41` (`41=(83-1)/2`), Finnish Vowel-Harmony `3-Class`, & `4-Phase` Cyclic-Space `2-Class`

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`):
  1. **Part 1 — Maximal Zero-Repeat Alphabet Sizes `K in {38, 39, 40, 41}` (`s in [K..83-K]`, `20` `(K, s)` pairs; `K=41 = Space+26 Letters+10 Digits+4 Punct = (83-1)/2`):**
     - `CAT43 + NONCAT237 + PRNG10` (`3,577` `B`: Noita LuaJIT 2.1 + 9 modern engines) x `20` `(K,s)` in Plain `POST-STEP` (`71,540`), Unbounded `max_wlen=0` (`71,540`), and `PRE-STEP` (`71,540`).
     - `CAT43 + NONCAT237` (`280` `B`) x `20` `(K,s)` in Zero-Prior Binary `z in {0,1}^*` (`max_wlen=0, no_adj=False`: `5,600`) and `OMIT_PREV` (`5,600`).
     - `3-Class VOWELS_5` on `K=38..41` (`TOP8 B x 6 rels x 20 (K,s) = 960` rules, `cap=1,000,000`).
  2. **Part 2 — Finnish Vowel-Harmony `3-Class` (`K=29 {sp, a..z, ä, ö}`, `TOP8 B x 6 rels x 28s [28..55]`, `cap=500,000`):** `FIN_FRONT3` (`{ä,ö,y}`), `FIN_BACK3` (`{a,o,u}`), `FIN_V5_K29` (`{a,e,i,o,u}`) = `4,032` rules.
  3. **Part 3 — `4-Phase` Cyclic-Space `2-Class` (`space k` uses `B_{k mod 4}`, exhaustive over `init_ph in 0..3`, `cap=200,000`):** `(B, B^2, B^3, B^4)` & `(B, B^{-1}, B^2, B^{-2})` across `CAT43 x 32s` (`2,752`) + distinct `TOP8` 4-cycles x `32s` (`1,792`) = `4,544` rules.
- **Script:** `r3_k38_41_max_alphabet_and_finnish_harmony.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`4/4` PASS)
- `CALIB1 K=41 s=41 M0`: `status=1`
- `CALIB2 K=41 PRE-STEP FO`: `status=1`
- `CALIB3 4-PHASE M0/FO/FI`: `status=1`
- `CALIB4 FIN_FRONT3 K=29`: `status=1`

## Results (`235,356` rules, `1,859.7s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `K38_41_ALL3577_PLAIN` | 71,540 | 71,540 | 100.00% | 0 | 0 | 200.7s |
| `K38_41_ALL3577_UNB` (`wlen=0`) | 71,540 | 71,540 | 100.00% | 0 | 0 | 299.9s |
| `K38_41_280B_ZFREE` (`wlen=0, no_adj=F`) | 5,600 | 5,600 | 100.00% | 0 | 0 | 92.7s |
| `K38_41_280B_OMIT` | 5,600 | 5,600 | 100.00% | 0 | 0 | 98.3s |
| `K38_41_ALL3577_PRE` | 71,540 | 71,540 | 100.00% | 0 | 0 | 943.0s |
| `3C_V5_K38_1M` | 384 | 308 | 80.21% | 0 | 76 | 26.5s |
| `3C_V5_K39_1M` | 288 | 204 | 70.83% | 0 | 84 | 22.6s |
| `3C_V5_K40_1M` | 192 | 113 | 58.85% | 0 | 79 | 17.4s |
| `3C_V5_K41_1M` | 96 | 50 | 52.08% | 0 | 46 | 9.6s |
| `FIN_FRONT3_K29` | 1,344 | 1,344 | 100.00% | 0 | 0 | 14.1s |
| `FIN_BACK3_K29` | 1,344 | 1,344 | 100.00% | 0 | 0 | 17.0s |
| `FIN_V5_K29` | 1,344 | 1,344 | 100.00% | 0 | 0 | 22.8s |
| `4PHASE_POW_CAT43` | 2,752 | 2,752 | 100.00% | 0 | 0 | 8.5s |
| `4PHASE_TOP8_MIX` | 1,792 | 1,792 | 100.00% | 0 | 0 | 1.4s |
| **TOTAL** | **235,356** | **235,071** | **99.8789%** | **0** | **285** | **1,859.7s** |

## Scope & Interpretation
- **Observed:** `235,071/235,356` (`99.8789%`) exact `NO`, `0` `SAT`, `285` `CAP` (all `285` `CAP` are exclusively in `3C_V5_K38..41` and are `UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** `100.0000%` of all `225,820` `K=38..41` `2-Class` rules across `CAT43 + NONCAT237 + PRNG10` (Plain, Unbounded `max_wlen=0`, Zero-Prior `z`, `OMIT_PREV`, and `PRE-STEP`), `100.00%` of all `4,032` Finnish Vowel-Harmony `3-Class` rules, `100.00%` of all `4,544` `4-Phase` Cyclic-Space rules, and `675/960` (`70.31%`) of `3C_V5_K38..41`.
- **Revisit conditions:** Higher caps on `3C_V5_K38..41`, arbitrary unstructured `B`, or unbracketed Finnish `3-Class`.
