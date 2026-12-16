# N1585 — All-Modes Closure on Exact `RS02` `poro`/`gummikana` Engine PRNG & Double-`std::random_shuffle` `B`s (`PRE-STEP`, `OMIT_PREV`, `UNB0`, `ZFREE`, `FIN29`, & `3-Class V5`: `527,732/527,732 = 100.0000%` NO, `0` CAP)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`. Closes the `N1581` revisit condition across all major modes using the exact `RS02` `poro`/`gummikana` PRNGs (`Global_LGMRandom` Park–Miller post-2014 floor & pre-2014 `+0.5` bug, `CFastRandom` `seed^12` & raw, `platform_desktop` ANSI LCG; single & double `std::random_shuffle` + backward FY, Pull & Scatter):
  - **Core `3,382 B` set (`seeds 1..100` + `35` human constants):**
    - `PORO_CORE_PRE_32S` (`PRE-STEP`, `32s [26..57]`: `108,224` rules)
    - `PORO_CORE_OMIT_22S` (`OMIT_PREV_OUTPUT`, `22` viable strides: `74,404` rules)
    - `PORO_CORE_UNB0_32S` (`max_wlen=0`, `32s`: `108,224` rules)
    - `PORO_CORE_ZFREE_32S` (`max_wlen=0, no_adj=False`, `32s`: `108,224` rules)
    - `PORO_CORE_FIN29_28S` (Finnish `K=29`, `28s [28..55]`: `94,696` rules)
  - **Human-seed `566 B` set (`21` iconic/human seeds `0, 1..5, 7, 13, 39, 42, 83, 145, 666, 777, 1234, 1337, 2019, 2020, 4141, 52149, 1234567`):**
    - `PORO_HUMAN_3C_V5` (`3-Class VOWELS_5`, `6 rels x 10 core s`, bracketed `d=0,3,8`, `cap=300k`: `33,960` rules).
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 PORO_FR_DBL PRE    ]`: `status=1`
  - `[CALIB2 PORO_PM_PRE FIN29  ]`: `status=1`
  - `[CALIB3 PORO_ANSI_DBL 3CV5 ]`: `status=1`

## Results (`1,827.7s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PORO_CORE_PRE_32S` | 108,224 | 108,224 | 100.00% | 0 | 0 | 319.0s |
| `PORO_CORE_OMIT_22S` | 74,404 | 74,404 | 100.00% | 0 | 0 | 634.7s |
| `PORO_CORE_UNB0_32S` | 108,224 | 108,224 | 100.00% | 0 | 0 | 2.4s |
| `PORO_CORE_ZFREE_32S` | 108,224 | 108,224 | 100.00% | 0 | 0 | 2.4s |
| `PORO_CORE_FIN29_28S` | 94,696 | 94,696 | 100.00% | 0 | 0 | 352.8s |
| `PORO_HUMAN_3C_V5` | 33,960 | 33,960 | 100.00% | 0 | 0 | 429.7s |
| **TOTAL** | **527,732** | **527,732** | **100.0000%** | **0** | **0** | **1,827.7s** |

## Takeaways & Scope Boundaries
- Achieves **`100.0000%` exact `NO` (`0` SAT, `0` CAP)** across all `527,732` `poro`/`gummikana` engine rules (`PRE-STEP`, `OMIT_PREV`, `UNB0`, `ZFREE`, `FIN29`, and `3-Class VOWELS_5`).
- Untested `poro` seeds `>100` (outside the `35` human constants), unbracketed `3-Class`, and arbitrary unstructured `B` remain outside scope.
