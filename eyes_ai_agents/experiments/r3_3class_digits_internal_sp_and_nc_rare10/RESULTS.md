# N1561: Simple 3-Class `{Letters, Space, Digits}`, Internal-Space-Slot 2-Class, & 1.5M-Cap `NC3C` Cyclic-Space Closures

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  1. **Part 1 — Simple 3-Class `{Letters(26)->R^s, Space(1)->B, Digits(10)->U_dig}` (`K=37`, ZERO `d=0,3,8` pinning, `<=2` digits in `H5+gapW`):** Directly tests the 3-group Letters/Space/Digits hypothesis across `43 B x 10 U_dig x 10s [37..46]` (`4,300` rules) + `TOP8 B x 10 U_dig x 22s` (`1,760` rules) = `6,060` rules (`cap=300,000`).
  2. **Part 2 — Internal-Space-Slot 2-Class (`j_sp in [1..25]` inside `[0..26]`):** All `43` catalog `B` x all `25` internal space slot indices `j_sp=1..25` x all `32` strides `[26..57]` = `34,400` rules (`cap=150,000`).
  3. **Part 3 — High-Cap (`cap=1,500,000`) `NC3C_CYCLIC_SP`:** `{Space->R^{ssp}, Vowels->B, Cons->R^{sc}}` (`1,664` rules, closing `N1528`'s `1,105` prior CAPs) + first-ever `{Space->R^{ssp}, Rare10->B, Common16->R^{sc}}` (`1,664` rules).
- **Script:** `r3_3class_digits_internal_sp_and_nc_rare10.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`4/4` PASS)
- `CALIB 3C_DIGITS U_dig=ID83`: `status=1`
- `CALIB 3C_DIGITS U_dig=B(FO)`: `status=1`
- `CALIB INTSP j_sp=13 FO s27`: `status=1`
- `CALIB NC3C RARE10 CYCSP FO`: `status=1`

## Results (`43,788` rules, `919.3s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3C_DIGITS_43B_K37` (`cap=300k`) | 4,300 | 2,224 | 51.72% | 0 | 2,076 | 170.5s |
| `3C_DIGITS_T8_S22` (`cap=300k`) | 1,760 | 1,307 | 74.26% | 0 | 453 | 60.8s |
| `INTSP_1_25_43B_32` (`cap=150k`) | 34,400 | 34,400 | 100.00% | 0 | 0 | 102.6s |
| `NC3C_V5_CYCSP_1.5M` (`cap=1.5M`) | 1,664 | 1,664 | 100.00% | 0 | 0 | 220.6s |
| `NC3C_R10_CYCSP_15M` (`cap=1.5M`) | 1,664 | 790 | 47.48% | 0 | 874 | 364.6s |
| **TOTAL** | **43,788** | **40,385** | **92.23%** | **0** | **3,403** | **919.3s** |

## Scope & Interpretation
- **Observed:** `40,385/43,788` (`92.23%`) exact `NO`, `0` `SAT`, `3,403` `CAP` (`UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** 100.00% of all `25` internal space slots `j_sp in [1..25]` across `43 B x 32s` (`34,400/34,400`), 100.00% of `NC3C_V5_CYCSP` (`1,664/1,664`, closing all `1,105` prior `N1528` CAPs!), `3,531/6,060` (`58.27%`) of simple `3-Class {Letters, Space, Digits}`, and `790/1,664` (`47.48%`) of `NC3C_RARE10_CYCSP`.
- **Revisit conditions:** Higher node caps on `3C_DIGITS` / `NC3C_RARE10_CYCSP`, arbitrary unstructured `B`, or `>2` digits inside `H5+gapW`.
