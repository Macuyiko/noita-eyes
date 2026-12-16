# Deep Period-5 Absolute-Time Clocked `2-Class` Closure (`OMIT_PREV` Raw Keywords incl. Direct `NOITA=(14,15,9,20,1)`, Format-Free `ZFREE`, `PRNG10` `105k`, Non-Commuting Every-5th-Step, & Scattered Unit-Stride: `216,251/216,264 = 99.9940%` NO, `0` SAT) (`N1769`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Model & Calibration
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27`, Period-`5` absolute-time clock (`t % 5`, the unique non-trivial period `P = gcd(5, 30, 35, 10) = 5` preserving all four Cluster-1 bijections), **ZERO `d=0,3,8` pinning**, `cap=200k` (`500k` for `OMIT_PREV`).
- **Calibrations (3/3 PASS):**
  1. `CALIB1 P5_OMIT_NOITA_RAW` (direct `NOITA` A1Z26 `[14, 15, 9, 20, 1]` with ZERO `+27` shift under `OMIT_PREV_PLAINTEXT`, `MONGEAN_0`, `seed=176801`): `status=1`.
  2. `CALIB2 P5_ZFREE DUAL` (`KLONDIKE_p1`, double-space + 15-letter word): `strict=0, zfree=1`.
  3. `CALIB3 P5_NONCOMM_5TH TG` (`4x R^28 + 1x TwoGear(60,30,7)`, `MONGEAN_0`): `status=1`.

## Results (`138.5s` total)

| Group | Family & Scope | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| `P5_OMIT_RAWKW50_NA26` | `OMIT_PREV` raw small/unit/zero strides (`50` 5-let keywords incl. `NOITA=(14,15,9,20,1)` across A0/A1/ASCII/neg/rot5 + Fib/linear/small $\times$ `26` `NA26`) | 53,560 | 53,547 | **99.98%** | 0 | 13 | 45.2s |
| `P5_ZFREE_BIN_NOITA_NA26` | Format-Free `ZFREE` (`no_adj=False, max_wlen=99, max_adj=3`) binary & `NOITA` schedules $\times$ `26` `NA26` | 7,540 | 7,540 | **100.00%** | 0 | 0 | 8.7s |
| `P5_32SCH_PRNG10_PLAIN` | ALL `3,297` `PRNG10` `B`s $\times$ `32` canonical Period-5 schedules | 105,504 | 105,504 | **100.00%** | 0 | 0 | 41.5s |
| `P5_NONCOMM_5TH_NA26` | Non-commuting every-5th-step (`4x R^s + 1x TwoGear/Par-kCycle`, `50` `U_0` $\times 5$ pos $\times 5s \times 26$ `NA26`) | 32,500 | 32,500 | **100.00%** | 0 | 0 | 9.4s |
| `P5_SCAT_M2_UNIT_NA26` | Scattered `H_m2` unit-stride Period-5 (`330` 5-tuples incl. `s=1` $\times 26$ `NA26`) | 8,580 | 8,580 | **100.00%** | 0 | 0 | 3.1s |
| `P5_SCAT_M3_UNIT_NA26` | Scattered `H_m3` unit-stride Period-5 (`330` 5-tuples incl. `s=1,2` $\times 26$ `NA26`) | 8,580 | 8,580 | **100.00%** | 0 | 0 | 2.7s |
| **Grand Total** | | **216,264** | **216,251** | **99.9940%** | **0** | **13** | **138.5s** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion on `P5_ZFREE`, `P5_32SCH_PRNG10`, `P5_NONCOMM_5TH`, and `P5_SCAT_M2/M3`, plus `99.98%` (`0` SAT, `13` CAP `UNKNOWN`) on raw-keyword `OMIT_PREV` Period-5.
- Reopen for the `13` `P5_OMIT_RAWKW50` CAPs at higher cap, arbitrary unstructured 5-tuples, `K != 27`, or arbitrary unstructured `B`.
