# First-Ever Scattered Non-Arithmetic & All-40 Arithmetic-Progression Readouts $H \subset \mathbb{Z}_{83}$ Enabling Unit Stride $s = 1, 2, 3$ Zero-Repeat Across Non-Affine Decks (`240,008/240,008 = 100.0000%` NO, `0` CAP) (`N1766`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Motivation, Model, & Calibration
- **Motivation:** Under a contiguous read window `[0..26]`, small/unit cyclic strides (`s = 1, 2, 3`) produce repeats. Under a scattered or arithmetic-progression 27-slot readout $H \subset \mathbb{Z}_{83}$ (`0 in H`), unit stride **`s = 1`** (e.g. even slots `H_m2 = {0, 2, 4, ..., 52}`, or any 27-slot independent set on the 83-cycle) and **`s = 2, 3`** are **100% strictly zero-repeat** ($H \cap (H + s) = \emptyset$). While `N1742`/`N1750`/`N1759` covered arithmetic readouts for `AGL(1, 83)`, non-affine `B`s had never been tested under arithmetic-progression or scattered non-arithmetic readouts.
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `K=27` (`|H|=27`, `Space=0`), `U_0 = R^s`, `U_1 = B`, `cap=150k` (`200k` for `ZFREE`).
- **Calibrations (4/4 PASS):**
  1. `CALIB1 ARITH m=2 s=1 UNIT PL` (`H_m2`, unit stride `s=1`, `MONGEAN_0`): `status=1`.
  2. `CALIB2 ARITH m=3 s=2 PRE` (`H_m3`, `s=2`, `KLONDIKE_p1`, `PRE-STEP`): `status=1`.
  3. `CALIB3 SCAT NONARITH s=1 PL` (non-arithmetic `SCAT_QR_S1`, unit stride `s=1`, `MONGEAN_0`): `status=1`.
  4. `CALIB4 ARITH m=2 s=1 DUAL ZF` (double-space + 15-letter word): `strict=0, zfree=1`.

## Results (`833.0s` total)

| Group | Layouts & `B` Set | Mode / Strides | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `ARITH40_NA26_PLAIN` | ALL `40` $H_m$ (`m=2..41`) $\times$ `26` non-aff `CAT43` | Plain, ALL `30` zr `s` (incl. `s=1`) | 31,200 | 31,200 | **100.00%** | 0 | 0 | 110.8s |
| `ARITH40_NA26_PRE` | ALL `40` $H_m$ (`m=2..41`) $\times$ `26` non-aff `CAT43` | `PRE-STEP`, ALL `30` zr `s` | 31,200 | 31,200 | **100.00%** | 0 | 0 | 129.6s |
| `ARITH40_NA26_ZFREE` | ALL `40` $H_m$ (`m=2..41`) $\times$ `26` non-aff `CAT43` | `ZFREE`, `10` zr `s` (incl. `s=1`) | 10,400 | 10,400 | **100.00%** | 0 | 0 | 98.9s |
| `ARITH9_NC194_NEW80_PL` | `9` flagship $H_m$ $\times$ `274` non-aff (`194` `NC237` + `80` New4) | Plain, ALL `30` zr `s` | 73,980 | 73,980 | **100.00%** | 0 | 0 | 196.4s |
| `SCAT200_NONARITH_NA26` | `200` truly non-arith scattered $H$ $\times$ `26` non-aff `CAT43` | Plain, ALL zr `s` per $H$ (incl. `s=1,2`) | 38,428 | 38,428 | **100.00%** | 0 | 0 | 116.1s |
| `SCAT200_S1_UNIT_B274` | `200` truly non-arith scattered $H$ $\times$ `274` non-aff `B`s | Plain, **UNIT STRIDE `s=1`** | 54,800 | 54,800 | **100.00%** | 0 | 0 | 164.6s |
| **Grand Total** | | | **240,008** | **240,008** | **100.0000%** | **0** | **0** | **833.0s** |

## Scope & Limitations
- Exact `100.0000%` zero-CAP exclusion within the stated Cluster-1 `2-Class` XGAK model (`K=27`, `Space=0`, `U_0 = R^s`, `U_1 = B`, arbitrary $P_0 \in S_{83}$) across ALL `40` arithmetic-progression readouts (Plain, `PRE-STEP`, `ZFREE`) and `200` truly non-arithmetic scattered unit-stride readouts.
- Reopen for arbitrary unstructured 27-subsets $H \subset \mathbb{Z}_{83}$ outside these `240` layouts, `K != 27`, `>= 3`-Class scattered readouts, or arbitrary unstructured `B`.
