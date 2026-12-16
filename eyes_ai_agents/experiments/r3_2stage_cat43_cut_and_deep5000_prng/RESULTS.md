# N1556: All `43x43` 2-Stage Catalog Compositions, All `43x82x2` Cut-Shifted Catalog `B`s, & Deep Integer Seeds `0..5,000` Across 4 Core PRNGs (`858,304/858,304 = 100.0000%` NO, `0` CAP)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_2stage_cat43_cut_and_deep5000_prng.py`.
- **Model**: `2-Class` Plain `K=27` XGAK over arbitrary $P_0 \in S_{83}$ (Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1`, `no_adj=True`, `max_wlen=12`, ALL `32` zero-repeat strides `[26..57]`, `cap=150,000`) across three `0%`-tested structured & deep-PRNG $B$ families:
  1. **`CAT43_2STAGE_32S`**: ALL `43 x 43 = 1,849` 2-stage catalog compositions $B_a \circ B_b$ (`1,631` unique non-cyclic $B \times 32s = 52,192$ rules).
  2. **`CAT43_CUT82_32S`**: ALL `43` catalog $B_a \times$ ALL `82` cyclic cuts ($R^k \circ B_a$ and $B_a \circ R^k$, `5,188` fresh unique non-cyclic $B \times 32s = 166,016$ rules).
  3. **`DEEP5000_PRNG_32S`**: ALL integer seeds `0..5,000` across `4` core engine/script PRNGs — **exact Noita LuaJIT 2.1** 4-state Tausworthe (`math.randomseed`), **Park-Miller `16807`** (Noita `ProceduralRandom` LCG), **C++ `std::mt19937`**, and **Python `random.Random`** (`20,003` fresh unique non-cyclic $B \times 32s = 640,096$ rules).

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 3/3)
- `[CALIB 2STAGE FO o P3  s27 ]`: **`status=1`**
- `[CALIB CUT R17 o M0    s35 ]`: **`status=1`**
- `[CALIB LUAJIT21 sd4096 s56 ]`: **`status=1`**

## Results (`570.5s` total)
| Block | Unique $B$ | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `CAT43_2STAGE_32S` | 1,631 | 52,192 | 52,192 | 100.00% | 0 | 0 | 41.6s |
| `CAT43_CUT82_32S` | 5,188 | 166,016 | 166,016 | 100.00% | 0 | 0 | 113.5s |
| `DEEP5000_PRNG_32S` | 20,003 | 640,096 | 640,096 | 100.00% | 0 | 0 | 414.4s |
| **Total** | **26,822** | **858,304** | **858,304** | **100.0000%** | **0** | **0** | **570.5s** |

## Scope & Caveats
- All **`858,304/858,304 (100.0000%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`**, **`0` `CAP`**.
- Scatter convention ($B^{-1}$), `PRE-STEP`, `OMIT_PREV`, double-space, `K != 27`, seeds `> 5,000`, and arbitrary unstructured $B$ remain outside scope.
