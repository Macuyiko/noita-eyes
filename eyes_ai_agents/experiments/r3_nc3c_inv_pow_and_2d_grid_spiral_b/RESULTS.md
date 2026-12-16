# N1586 — Non-Commuting `3-Class` `{Letters, Space, Punct(4)/Digits(10)}` (`1,509/1,536 = 98.24%` NO) & All `943` `RS02 E5/F12/G3` 2D Grid / Snake / Spiral / Diagonal `B`s Across 8 Modes (`208,650/208,650 = 100.0000%` NO, `0` CAP)

## Setup & Provenance
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Model & Scope:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), arbitrary `P_0 in S_83`.
  - **Part 1 — Non-Commuting `3-Class` `{Letters(26)->R^s, Space(1)->B, Punct(4)/Digits(10)->U_spec}`** where `U_spec in {B^{-1}, B^2, R^s o B, B o R^s, REV, MONGEAN_0/FARO_OUT}` (`<=2` specials in `privE` and `<=2` in `H5+gapW`, bracketed `d=0,3,8`, `max_wlen=12`, `cap=500k`): `NC3C_PUNCT4_K31_T8` (`1,056` rules) & `NC3C_DIG10_K37_T8` (`480` rules).
  - **Part 2 — All `943` Unique `RS02 E5/F12/G3` 2D Grid / Snake / Spiral / Diagonal `B`s (`W = 2..41`, Pull & Scatter; `core = 177` for `W in [3..13, 39]`):** Swept across Plain `K=27` (`32s`), `ASCII-32` (`32s`), `OMIT_PREV` (`22s`), `UNB0` (`max_wlen=0`, `32s`), `ZFREE` (`max_wlen=0, no_adj=False`, `32s`), `FIN29` (`28s`), `PRE-STEP` (`32s`), and `3-Class VOWELS_5` (`177 core B x 6 rels x 10 core s = 10,620` rules, `cap=300k`).
- **Calibrations (`3/3` PASS):**
  - `[CALIB1 NC3C_PUNCT B^-1 FO ]`: `status=1` (planted with real punct in `privE`, `H5`, `gapE`)
  - `[CALIB2 GRID2D Spiral9 Pln ]`: `status=1`
  - `[CALIB3 GRID2D PRE-STEP    ]`: `status=1`

## Results (`599.7s`)

| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `NC3C_PUNCT4_K31_T8` | 1,056 | 1,056 | 100.00% | 0 | 0 | 23.5s |
| `NC3C_DIG10_K37_T8` | 480 | 453 | 94.38% | 0 | 27 | 22.2s |
| `GRID2D_PLAIN_32S` | 30,176 | 30,176 | 100.00% | 0 | 0 | 34.8s |
| `GRID2D_ASCII32_32S` | 30,176 | 30,176 | 100.00% | 0 | 0 | 48.1s |
| `GRID2D_OMIT_22S` | 20,746 | 20,746 | 100.00% | 0 | 0 | 80.9s |
| `GRID2D_UNB0_32S` | 30,176 | 30,176 | 100.00% | 0 | 0 | 0.7s |
| `GRID2D_ZFREE_32S` | 30,176 | 30,176 | 100.00% | 0 | 0 | 0.7s |
| `GRID2D_FIN29_28S` | 26,404 | 26,404 | 100.00% | 0 | 0 | 63.6s |
| `GRID2D_PRE_32S` | 30,176 | 30,176 | 100.00% | 0 | 0 | 76.1s |
| `GRID2D_CORE_3C_V5` | 10,620 | 10,620 | 100.00% | 0 | 0 | 169.0s |
| **TOTAL** | **210,186** | **210,159** | **99.9872%** | **0** | **27** | **599.7s** |

## Takeaways & Scope Boundaries
- All `208,650 / 208,650` (`100.0000%`, `0` CAP) 2D grid/snake/spiral/diagonal `B` rules across all 8 modes are exact `NO`, and non-commuting `3-Class` `{Letters, Space, Punct(4)/Digits(10)}` is `98.24%` (`1,509/1,536`, `0` SAT) exact `NO` (`100%` on `Punct(4)`).
- `27` `NC3C_DIG10` CAP rules remain `UNKNOWN`; `>2` specials in `H5+gapW`, unbracketed `3-Class`, and arbitrary unstructured `B` remain outside scope.
