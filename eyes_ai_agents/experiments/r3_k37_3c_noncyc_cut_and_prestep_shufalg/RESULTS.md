# N1560: Alphanumeric `K=37` & Punctuated `K=30/33` `3-Class`, Non-Cyclic `2-Gen` (`43x42 OMIT` & `43x43 Cut-Shifted`), & `PRE-STEP`/`OMIT_PREV` on All 5 Shuffle-Algorithm Variants (`123,910/124,749 = 99.33%` NO)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_k37_3c_noncyc_cut_and_prestep_shufalg.py`.
- **Models (0% previously tested)**:
  1. **Part 1 — Alphanumeric `K=37` & Punctuated `K=30/33` Commuting `3-Class` XGAK** (digits `'0'..'9'` or punctuation inside the Consonant class, bracketed `d=0,3,8`, `TOP8 B x 6` natural rels, `cap=500k`): `3C_V5_K30_PUNCT` (`1,152`), `3C_V5_K33_PUNCT` (`864`), `3C_V5_K37_ALNUM` (`480`), `3C_ALPH_K37_ALN` (`480`), `3C_EVEN_K37_ALN` (`480`) = `3,456` rules.
  2. **Part 2 — Pure Non-Cyclic `OMIT_PREV` & Cut-Shifted Non-Cyclic `2-Generator` `2-Class` XGAK** (NO cyclic $R^s$ generator, `cap=200k`): `NONCYC_43x42_OM` (`1,806`), `R27B_x_B_43x43` (`1,849`), `R41B_x_B_43x43` (`1,849`), `R56B_x_B_43x43` (`1,849`) = `7,353` rules.
  3. **Part 3 — `PRE-STEP` & `OMIT_PREV` on the `5` Alternative Programmer Shuffle Algorithms (`FWD_FY`, `NAIVE_SWP`, `SORT_RAND`, `FLTFY_BWD`, `FLTFY_FWD`)** for Noita LuaJIT 2.1 & Park-Miller `16807` (`2,110` unique $B$): `PRE_SHUFALG5_32S` (`67,520`) & `OMIT_SHUFALG5_22` (`46,420`) = `113,940` rules (`cap=150k`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 3/3)
- `[CALIB 3C_V5 K=37 ALPHANUM FO s40/80 ]`: **`status=1`**
- `[CALIB NONCYC 2-GEN (R27oFO, M0)     ]`: **`status=1`**
- `[CALIB PRE-STEP LJ NAIVE_SWAP sd42   ]`: **`status=1`** (direct step-first!)

## Results (`526.2s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3C_V5_K30_PUNCT` | 1,152 | 1,152 | 100.00% | 0 | 0 | 56.9s |
| `3C_V5_K33_PUNCT` | 864 | 813 | 94.10% | 0 | 51 | 43.4s |
| `3C_V5_K37_ALNUM` | 480 | 307 | 63.96% | 0 | 173 | 19.9s |
| `3C_ALPH_K37_ALN` | 480 | 178 | 37.08% | 0 | 302 | 21.6s |
| `3C_EVEN_K37_ALN` | 480 | 168 | 35.00% | 0 | 312 | 20.0s |
| `NONCYC_43x42_OM` | 1,806 | 1,806 | 100.00% | 0 | 0 | 46.5s |
| `R27B_x_B_43x43` | 1,849 | 1,849 | 100.00% | 0 | 0 | 4.8s |
| `R41B_x_B_43x43` | 1,849 | 1,849 | 100.00% | 0 | 0 | 4.5s |
| `R56B_x_B_43x43` | 1,849 | 1,848 | 99.95% | 0 | 1 | 4.8s |
| `PRE_SHUFALG5_32S` | 67,520 | 67,520 | 100.00% | 0 | 0 | 141.3s |
| `OMIT_SHUFALG5_22` | 46,420 | 46,420 | 100.00% | 0 | 0 | 162.4s |
| **Total** | **124,749** | **123,910** | **99.33%** | **0** | **839** | **526.2s** |

## Scope & Caveats
- **`123,910/124,749 (99.33%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`** (including `100.00%` on all `113,940` `PRE-STEP`/`OMIT_PREV` shuffle-algorithm variant rules and `7,352/7,353` non-cyclic 2-gen rules!).
- **`839` `CAP`** rules (`838` in `3C` `K=33/37`, `1` in `R56B_x_B`) remain strictly **`UNKNOWN`**.
- Unbracketed `3C K=30/33/37`, higher caps, Scatter `PRE-STEP` shuffle variants, and arbitrary unstructured $B$ remain outside scope.
