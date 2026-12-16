# N1557: Word-Start `OMIT_PREV`/`FIX_SP0` (`16,949/16,956`), Non-Catalog & Engine-PRNG Multi-Band Homophonic (`124,590/124,590 = 100%`), & First-Ever `3-Class VOWELS_5` 3-Band Small Strides (`142,322/142,746 = 99.70%` NO)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_wordstart_ext_and_multiband_prng_3c.py`.
- **Models (0% previously tested)**:
  1. **Part 1 — Word-Start (`wl == 0`) Special-Step under `OMIT_PREV K=27` & Non-Cyclic `FIX_SP0`** (zero `d=0,3,8` pinning, `cap=200k`): `WSTART_OMIT_43B` (`5,676`), `WSTART_OMIT_T8P` (`1,232`), `WSTART_FIXSP0_T8` (`1,792`), `WSTART_FIXSP0_43` (`8,256`) = `16,956` rules.
  2. **Part 2 — Multi-Band Word-Position Homophonic (`M=3 stride=27` & `M=2 stride=41`) on `NONCAT237` & `PRNG10` (Noita LuaJIT 2.1 + 9 modern engine PRNGs)** (zero `d=0,3,8` pinning, `cap=200k`): `3BAND_NONCAT237_82` (`19,434`), `2BAND_NONCAT237_82` (`19,434`), `3BAND_PRNG10_S25` (`3,297 B x 25` small strides `[1..25]` = `82,425`), `3BAND_WLEN2_PRNG10` (`3,297` `(B, B^{-1})` with `U_let = id`!) = `124,590` rules.
  3. **Part 3 — First-Ever `3-Class VOWELS_5` `3-Band` Word-Position Homophonic (`M=3, stride=27`) on Small Strides `[1..25]`** (enabling `(sc, sv)` like `(1,2), (1,0), (0,1), (5,10)` with zero self-repeats; bracketed `d=0,3,8`, `TOP8 x 6 rels x 25s = 1,200` rules, `cap=500k`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 3/3)
- `[CALIB WSTART OMIT (M0,MK) s13]`: **`status=1`**
- `[CALIB WSTART FIXSP0 s27      ]`: **`status=1`**
- `[CALIB 3C_V5 3BAND s13/26 M0  ]`: **`status=1`**

## Results (`256.4s` total)
| Block | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `WSTART_OMIT_43B` | 5,676 | 5,669 | 99.88% | 0 | 7 | 26.2s |
| `WSTART_OMIT_T8P` | 1,232 | 1,232 | 100.00% | 0 | 0 | 1.0s |
| `WSTART_FIXSP0_T8` | 1,792 | 1,792 | 100.00% | 0 | 0 | 0.8s |
| `WSTART_FIXSP0_43` | 8,256 | 8,256 | 100.00% | 0 | 0 | 2.2s |
| `3BAND_NONCAT237_82` | 19,434 | 19,434 | 100.00% | 0 | 0 | 39.1s |
| `2BAND_NONCAT237_82` | 19,434 | 19,434 | 100.00% | 0 | 0 | 10.9s |
| `3BAND_PRNG10_S25` | 82,425 | 82,425 | 100.00% | 0 | 0 | 60.0s |
| `3BAND_WLEN2_PRNG10` | 3,297 | 3,297 | 100.00% | 0 | 0 | 0.2s |
| `3C_V5_3BAND_S25` | 1,200 | 783 | 65.25% | 0 | 417 | 115.9s |
| **Total** | **142,746** | **142,322** | **99.70%** | **0** | **424** | **256.4s** |

## Scope & Caveats
- **`142,322/142,746 (99.70%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`** (including `100.00%` on all `124,590` non-catalog/PRNG10 Multi-Band rules!).
- **`424` `CAP`** rules (`7` `WSTART_OMIT_43B`, `417` `3C_V5_3BAND_S25`) remain strictly **`UNKNOWN`**.
- Unbracketed `3-Class` 3-Band, negative small strides `[58..82]` on `3C_V5_3BAND`, non-`VOWELS_5` partitions, and arbitrary unstructured $B$ remain outside scope.
