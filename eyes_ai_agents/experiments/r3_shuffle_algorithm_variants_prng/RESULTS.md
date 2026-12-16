# N1558: Five Real-World Programmer Shuffle-Algorithm Variants (`FWD_FY`, `NAIVE_SWP`, `SORT_RAND`, `FLTFY_BWD`, `FLTFY_FWD`) Across LuaJIT 2.1, Park-Miller, PCG32, & Python in Pull & Scatter (`772,480/772,480 = 100.0000%` NO, `0` CAP)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_shuffle_algorithm_variants_prng.py`.
- **Model (0% previously tested)**: Prior PRNG sweeps (`N1501`/`N1538`/`N1544`/`N1556`) generated $B$ using only backward modulo Fisher-Yates (`for i=82..1: j=rng%(i+1)`). Here we close all **5 alternative real-world programmer shuffle implementations** in **BOTH Pull ($B$) and Scatter ($B^{-1}$) conventions** (`Plain K=27`, arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1`, `no_adj=True`, `max_wlen=12`, ALL `32` zero-repeat strides `[26..57]`, `cap=150k`):
  1. `FWD_FY`: Forward Fisher-Yates (`for i=0..81: j = i + rng % (83 - i); swap`)
  2. `NAIVE_SWP`: Classic 3-line indie-dev shuffle (`for i=0..82: j = rng % 83; swap`)
  3. `SORT_RAND`: 1-line sort-by-random-float (`sorted(range(83), key=lambda _: rng_float())`)
  4. `FLTFY_BWD`: Lua/JS/Python-2 backward float Fisher-Yates (`j = floor(rng_float() * (i + 1))`)
  5. `FLTFY_FWD`: Lua/JS/Python-2 forward float Fisher-Yates (`j = i + floor(rng_float() * (83 - i))`)
- **PRNGs & Seeds**: Exact **Noita LuaJIT 2.1** (4-state Tausworthe), **Park-Miller `16807`** (Noita `ProceduralRandom`), **PCG32**, and **Python `random.Random`** across integer seeds `0..300`, constants (`666, 777, 1337, 2019..2022, 314159, ...`), and `80` Noita/Finnish/Hermetic keywords (raw string + `FNV1a`/`DJB2`/`CRC32`) $\to$ **`24,140` unique $B$ (Pull + Scatter)** $\times 32s = 772,480$ rules.

## Mandatory Planted Arbitrary-$P_0$ Calibrations (100% Pass — 3/3)
- `[CALIB LJ NAIVE_SWAP sd42  ]`: **`status=1`**
- `[CALIB PM FWD_FY    sd1337 ]`: **`status=1`**
- `[CALIB PY SORT_RAND noita  ]`: **`status=1`** (direct Scatter!)

## Results (`493.8s` total)
| Shuffle Algorithm | Unique $B$ (Pull+Scatter) | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `FWD_FY_32S` | 4,828 | 154,496 | 154,496 | 100.00% | 0 | 0 | 99.1s |
| `NAIVE_SWP_32S` | 4,828 | 154,496 | 154,496 | 100.00% | 0 | 0 | 108.1s |
| `SORT_RAND_32S` | 4,828 | 154,496 | 154,496 | 100.00% | 0 | 0 | 73.7s |
| `FLTFY_BWD_32S` | 4,828 | 154,496 | 154,496 | 100.00% | 0 | 0 | 113.9s |
| `FLTFY_FWD_32S` | 4,828 | 154,496 | 154,496 | 100.00% | 0 | 0 | 98.5s |
| **Total** | **24,140** | **772,480** | **772,480** | **100.0000%** | **0** | **0** | **493.8s** |

## Scope & Caveats
- All **`772,480/772,480 (100.0000%)`** arbitrary-$P_0$ rules are **exact `NO`**, **`0` `SAT`**, **`0` `CAP`**.
- `PRE-STEP`, `OMIT_PREV`, double-space, `K != 27`, untested seeds/PRNGs, and arbitrary unstructured $B$ remain outside scope.
