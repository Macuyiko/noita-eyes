# N1559: `901,692`-Rule `OMIT_PREV K=27` Closure Across All `N1501` PRNG, `N1517` Structured, & `INV(PRNG10)` Scatter `B`s (`901,692/901,692 = 100.0000%` NO, `0` CAP)

- **Corpus**: `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals, previously exposed.
- **Script**: `scratch/r3_omit_prev_n1501_n1516_invprng10.py`.
- **Model**: `2-Class OMIT_PREV K=27` (omit `prev_c` from the 83-card deck before indexing `p`, enabling all `22` viable small/medium OMIT strides `[9..19] U [64..74]`; arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + E1`, `no_adj=True`, `max_wlen=12`, `cap=150,000`) across `40,986` unique non-cyclic $B$s:
  1. **`OMIT_N1501_28476`**: `23,052` unique keyword-seeded PRNG $B$s (Python / Park-Miller / MSVC / MT19937 across case-expanded Noita/Finnish/Hermetic lexicon $\times$ DJB2/FNV1a/SDBM/CRC32) $\times 22s = 507,144$ rules.
  2. **`OMIT_N1517_ALL`**: `14,637` fresh unique `N1517` structured / sub-deck / conjugate / cut-2 / swap / reversal / PRNG-ext $B$s $\times 22s = 322,014$ rules.
  3. **`OMIT_INV_PRNG10`**: `3,297` Scatter-convention ($B^{-1}$) LuaJIT 2.1 & 9 modern engine PRNG $B$s $\times 22s = 72,534$ rules.

## Mandatory Direct `OMIT_PREV` Planted Arbitrary-$P_0$ Calibrations (100% Pass — 2/2)
- `[CALIB OMIT PY:noita s13       ]`: **`status=1`**
- `[CALIB OMIT SCAT LUAJIT42 s68  ]`: **`status=1`** (direct Scatter + `OMIT_PREV`!)

## Results (`3,140.5s` total)
| Block | Unique $B$ | Rules | Exact `NO` | `NO %` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `OMIT_N1501_28476` | 23,052 | 507,144 | 507,144 | 100.00% | 0 | 0 | 2,117.9s |
| `OMIT_N1517_ALL` | 14,637 | 322,014 | 322,014 | 100.00% | 0 | 0 | 781.1s |
| `OMIT_INV_PRNG10` | 3,297 | 72,534 | 72,534 | 100.00% | 0 | 0 | 240.5s |
| **Total** | **40,986** | **901,692** | **901,692** | **100.0000%** | **0** | **0** | **3,140.5s** |

## Scope & Caveats
- All **`901,692/901,692 (100.0000%)`** arbitrary-$P_0$ `OMIT_PREV K=27` rules are **exact `NO`**, **`0` `SAT`**, **`0` `CAP`**.
- Together with `N1491`, `N1522`, `N1541`, and `N1543`, `OMIT_PREV K=27` is now `100.00%` closed across `>50,000` catalog, structured, keyword, and engine-PRNG $B$s (Pull & Scatter).
- Double-space, `K != 27`, non-viable OMIT strides, and arbitrary unstructured $B$ remain outside scope.
