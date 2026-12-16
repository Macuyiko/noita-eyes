# Complete Zero-Repeat Alphabet Ceiling `K = 38..41` (`206,580/206,580 = 100%`) + Complete `PRE-STEP` `3-Class` Closure Across All `26` Non-Affine `CAT43` (`25,896/25,896 = 100%`) + Prime-Power `AGL(1, 81)` & `PGL(2, 64)/PGL(2, 81)` Completion (`N1764`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Part 1 — Complete Zero-Repeat Alphabet Ceiling Closure (`K = 38, 39, 40, 41`, up to Exact Maximum $K_{\max} = \lfloor 83/2 \rfloor = 41$)
- **Model:** Arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + E1 + W1[63:93)`), `no_adj=True`, `max_wlen=12`, `cap=150k`, across ALL `20` remaining zero-repeat strides (`K=38`: `[38..45]`, `K=39`: `[39..44]`, `K=40`: `[40..43]`, `K=41`: `[41..42]`).
- **Calibrations (3/3 PASS):** `CALIB1 K38 PLAIN s=40 M0 = 1`, `CALIB2 K41 CEIL s=41 KL = 1`, `CALIB3 K41 PRE s=42 M0 = 1`.

| Group | `B` Family | Mode | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `K38_41_CAT43_PLAIN` | `43` `CAT43` | Plain | 860 | 860 | **100.00%** | 0 | 0 | 31.0s |
| `K38_41_CAT43_PRE` | `43` `CAT43` | `PRE-STEP` | 860 | 860 | **100.00%** | 0 | 0 | 36.3s |
| `K38_41_NC237_PLAIN` | `237` `NONCAT237` | Plain | 4,740 | 4,740 | **100.00%** | 0 | 0 | 71.5s |
| `K38_41_NC237_PRE` | `237` `NONCAT237` | `PRE-STEP` | 4,740 | 4,740 | **100.00%** | 0 | 0 | 59.9s |
| `K38_41_PRNG10_PLAIN` | `3,297` `PRNG10` | Plain | 65,940 | 65,940 | **100.00%** | 0 | 0 | 671.7s |
| `K38_41_SLIDE16_PLAIN` | `1,494` `Slide16` | Plain | 29,880 | 29,880 | **100.00%** | 0 | 0 | 49.0s |
| `K38_41_NEW4FAM_PLAIN` | `4,978` New 4 Non-Aff | Plain | 99,560 | 99,560 | **100.00%** | 0 | 0 | 1196.0s |
| **Part 1 Subtotal** | | | **206,580** | **206,580** | **100.0000%** | **0** | **0** | **2115.4s** |

## Part 2 — First-Ever `100.0000%` `3-Class` `PRE-STEP` E1-Anagram-Sound Closure Across All `26/26` Non-Affine `CAT43` × All `6` Remaining Modes
- **Model:** Arbitrary $P_0 \in S_{83}$, Exact Prime-83 Multiset-Anagram Union at `privW` & `d=4..7`, bracketed `d=0,3,8`, `PRE-STEP` (`Permute-Then-Emit`), `6 rels x 28s` (`26s` for `FIN8V`), `cap=3M`. Combined with `N1743` (`PRE_V5`) and `N1759` (Universal `AGL(1, 83)` Theorem on the `17` affine `CAT43` `B`s), **ALL `43/43` `CAT43` `B`s × ALL `7` `PRE-STEP` `3-Class` modes (`V5, SP26, ASCII-32, ALPH, EVEN, ETAO, FIN8V`) are `100.0000%` closed with `0` CAP!**
- **Calibration (PASS):** `CALIB4 PRE_ALPH 3C ANAG` (anagrammed `E1/W1`, `PRE-STEP`): `status=1`.

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PRE_SP26_NA26_3M` | 4,368 | 4,368 | **100.00%** | 0 | 0 | 150.7s |
| `PRE_ASC32_NA26_3M` | 4,368 | 4,368 | **100.00%** | 0 | 0 | 156.3s |
| `PRE_ALPH_NA26_3M` | 4,368 | 4,368 | **100.00%** | 0 | 0 | 261.5s |
| `PRE_EVEN_NA26_3M` | 4,368 | 4,368 | **100.00%** | 0 | 0 | 224.8s |
| `PRE_ETAO_NA26_3M` | 4,368 | 4,368 | **100.00%** | 0 | 0 | 286.4s |
| `PRE_FIN8V_NA26_3M` | 4,056 | 4,056 | **100.00%** | 0 | 0 | 312.0s |
| **Part 2 Subtotal** | **25,896** | **25,896** | **100.0000%** | **0** | **0** | **1391.7s** |
| **Part 1+2 Grand Total** | **232,476** | **232,476** | **100.0000%** | **0** | **0** | **3573.1s** |

## Part 3 — Prime-Power Finite-Field Addendum (`GF(64)` & `GF(81)` Completing ALL `7/7` Finite Fields with $65 \le |\mathbb{P}^1(\mathbb{F}_q)| \le 84$)
- **Planted Controls (3/3 PASS):** `AGL(1, 81)` (`40` surv), `PGL(2, 64)` 4-map (`6` hits), `PGL(2, 81)` 4-map (`4` hits).
- **Real Cluster-1 Results:**
  - `AGL(1, 81)` (`W1S+H6` alone, `81` pts): **`0` survivors** (`0.03s`) -> completes ALL `6/6` finite fields `AGL(1, q)` with $65 \le q \le 83$ ($q \in \{67, 71, 73, 79, 81, 83\}$)!
  - `PGL(2, 64)` (`|G|=262,080`, `65` pts, `4.72 x 10^21` 4-tuples): `W1S+H6 = 18 -> +H5 (no H1) = 0, +H1 (no H5) = 0, ALL4 = 0` (`0.65s`)!
  - `PGL(2, 81)` (`|G|=531,360`, `82` pts, `7.97 x 10^22` 4-tuples): `W1S+H6 = 132 -> +H5 (no H1) = 0, +H1 (no H5) = 0, ALL4 = 0` (`1.36s`)!
  -> Combined with `N1762`, **ALL `7/7` finite-field projective linear groups `PGL(2, q)` ($q \in \{64, 67, 71, 73, 79, 81, 83\}$) are universally impossible on Cluster-1 (`W1S+H6+H5` or `W1S+H6+H1`)!**

## Scope & Limitations
- Part 1+2 are exact `100.0000%` zero-CAP exclusions within the stated Cluster-1 models (`no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$). Part 3 is explicitly model-conditional on exact constant-bijection Cluster-1 maps.
- Reopen for `K >= 42` (non-zero-repeat / `OMIT_PREV`), unbracketed `PRE-STEP` `3-Class`, `>= 4`-Class, or arbitrary unstructured `B`.
