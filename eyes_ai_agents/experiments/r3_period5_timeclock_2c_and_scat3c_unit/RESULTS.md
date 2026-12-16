# First-Ever Period-5 Absolute-Time Clocked `2-Class` Deck Ciphers (`273,792/273,792 = 100%`) + First-Ever Scattered Unit-Stride `3-Class` (`6,136/6,136 = 100%`; Total `279,928/279,928 = 100.0000%` NO, `0` CAP) (`N1768`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Motivation, Model, & Calibration
- **Period-5 Structural Motivation:** All four Cluster-1 relative window shifts (`H5`: `+5`, `W1S`: `+30`, `H1`: `+35`, `H6`: `+10`) are exact multiples of `5` ($\gcd(5, 30, 35, 10) = 5$). Thus Period-`5` is the **unique** non-trivial absolute-time period $P > 1$ whose step-clocked transition schedule $(U_{\text{let}}[t \bmod 5], U_{\text{sp}}[t \bmod 5])$ automatically preserves all four constant bijections `H5, W1S, H1, H6` (and `E1`) simultaneously.
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27`, `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning** in Part 1 (`cap=200k`), E1-anagram-sound `3-Class` in Part 2 (`cap=2M`).
- **Calibrations (4/4 PASS, `status=1`):**
  1. `CALIB1 P5_TIME_PLAIN` (`[28,31,35,41,48]`, `MONGEAN_0`): `status=1`.
  2. `CALIB2 P5_TIME_PRE` (`[28,31,35,41,48]` + alternating `[M0, M0^{-1}]`, `PRE-STEP`): `status=1`.
  3. `CALIB3 P5_NOITA_KW KL` (`NOITA` A1+27 `[41,42,36,47,28]`, `KLONDIKE_p1`): `status=1`.
  4. `CALIB4 SCAT3C_M3 s1,2 V5` (`H_m3 = {0,3,...,78}`, unit strides `s0=1, s1=2`, anagrammed `E1/W1`): `status=1`.

## Results (`526.0s` total)

| Group | Family & Scope | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `P5_BIN30_NA26_PLAIN` | All `30` non-const 5-bit binary patterns $\times$ `RELS6` $\times$ `10s` $\times$ `26` non-aff `CAT43` (Plain) | 46,800 | 46,800 | **100.00%** | 0 | 0 | 18.2s |
| `P5_BIN30_NA26_PRE` | Same (`PRE-STEP`) | 46,800 | 46,800 | **100.00%** | 0 | 0 | 17.5s |
| `P5_PROG16_B106_PLAIN` | `16` structured 5-stride progressions $\times$ `106` non-aff `B`s (`NA26+NEW80`, Plain) | 10,176 | 10,176 | **100.00%** | 0 | 0 | 3.2s |
| `P5_PROG16_B106_PRE` | Same (`PRE-STEP`) | 10,176 | 10,176 | **100.00%** | 0 | 0 | 4.1s |
| `P5_NOITA20KW_NA26_PL` | `20` 5-letter thematic keywords (`NOITA, SILMA, HIISI, SAMPO, KOLMI, ...`) $\to$ `2,870` unique zero-repeat rotated schedules $\times$ `26` `NA26` (Plain) | 74,620 | 74,620 | **100.00%** | 0 | 0 | 24.7s |
| `P5_NOITA20KW_NA26_PRE` | Same (`PRE-STEP`) | 74,620 | 74,620 | **100.00%** | 0 | 0 | 34.4s |
| `P5_SPACE5_B106_PLAIN` | Period-5 alternating Space shuffles (`(B,B^{-1},...)`, `B^{1..5}`, `R^k o B`, `B o R^k`) $\times$ `106 B` (Plain) | 5,300 | 5,300 | **100.00%** | 0 | 0 | 1.7s |
| `P5_SPACE5_B106_PRE` | Same (`PRE-STEP`) | 5,300 | 5,300 | **100.00%** | 0 | 0 | 2.3s |
| `SCAT3C_M3_UNIT_V5_2M` | Scattered `H_m3={0,3,...,78}` `3-Class` `V5` (`s0=1,s1=2`, `(2,1)`, all `(1,s)` & `(2,s)` $\times$ `26` `NA26`) | 1,560 | 1,560 | **100.00%** | 0 | 0 | 71.7s |
| `SCAT3C_M3_UNIT_ALPH_2M` | Same (`ALPH`) | 1,560 | 1,560 | **100.00%** | 0 | 0 | 149.9s |
| `SCAT3C_M2_UNIT_V5_2M` | Scattered `H_m2={0,2,...,52}` `3-Class` `V5` (`(1,s)` & `(s,1)` $\times$ `26` `NA26`) | 1,508 | 1,508 | **100.00%** | 0 | 0 | 60.1s |
| `SCAT3C_M2_UNIT_ALPH_2M` | Same (`ALPH`) | 1,508 | 1,508 | **100.00%** | 0 | 0 | 83.1s |
| **Grand Total** | | **279,928** | **279,928** | **100.0000%** | **0** | **0** | **526.0s** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion within the stated Cluster-1 Period-5 time-clocked `2-Class` (Plain & `PRE-STEP`) and scattered unit-stride `3-Class` models (`arbitrary P_0 in S_83`, `no_adj=True`, `max_wlen=12`).
- Reopen for arbitrary unstructured 5-tuples outside these schedules, Period-5 `OMIT_PREV`/`ZFREE` (running next), `K != 27`, or arbitrary unstructured `B`.
