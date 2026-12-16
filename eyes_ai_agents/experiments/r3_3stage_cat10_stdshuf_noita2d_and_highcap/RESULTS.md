# N1562: 3-Stage Catalog Shuffles, Exact C++ `std::shuffle` / SHA-256-CTR, Noita 2D `SetRandomSeed(x, y)`, & 2M-Cap Closures

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`):
  1. **Part 1 (`TOP10_3STAGE_32S`):** All `10 x 10 x 10 = 1,000` 3-stage compositions `B_a o B_b o B_c` of `TOP10` catalog shuffles (both Pull `B` and Scatter `B^{-1}`, deduplicated non-cyclic = `1,585` unique `B`) x all `32` zero-repeat strides `[26..57]` (`50,720` rules, `K=27`).
  2. **Part 2a (`CPP_STDSHUF_SHA256`):** Exact C++ `std::shuffle` (`libstdc++` & `MSVC` unbiased rejection `uniform_int_distribution`) on `MT19937`, `SplitMix64`, `xoshiro256**` across integer seeds `0..200`, constants, and `FNV1a/DJB2` hashes of 80 keywords, plus cryptographic `SHA256-CTR` across all 7 shuffle variants (`libstdc++`, `MSVC`, `FWD_FY`, `NAIVE_SWP`, `SORT_RAND`, `FLTFY_BWD`, `FLTFY_FWD`) in Pull & Scatter (`6,704` unique `B` x `32s` = `214,528` rules).
  3. **Part 2b (`NOITA_2D_COORD_32S`):** Noita's exact in-game `SetRandomSeed(x, y)` 2D coordinate hash across `6` world seeds `{0,1,42,83,666,1337}` x `[-10..10]^2` in Pull & Scatter (`5,290` unique `B` x `32s` = `169,280` rules).
  4. **Part 3 (2M-Cap Closures):** `3C_V5_K37_ALN_2M` (`N1560` 480 rules) and `TRANS_V5_SAME_2M` / `TRANS_V5_FLIP_2M` (`N1549` 2,688 rules) at `cap = 2,000,000`.
- **Script:** `r3_3stage_cat10_stdshuf_noita2d_and_highcap.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`3/3` PASS)
- `CALIB 3STAGE M0oFOoP3 s27`: `status=1`
- `CALIB CPP_STDSHUF MT42 s35`: `status=1`
- `CALIB SHA256 NAIVE noita`: `status=1`

## Results (`437,696` rules, `573.2s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `TOP10_3STAGE_32S` (`1,585 B`) | 50,720 | 50,720 | 100.00% | 0 | 0 | 33.8s |
| `CPP_STDSHUF_SHA256` (`6,704 B`) | 214,528 | 214,528 | 100.00% | 0 | 0 | 106.8s |
| `NOITA_2D_COORD_32S` (`5,290 B`) | 169,280 | 169,280 | 100.00% | 0 | 0 | 105.8s |
| `3C_V5_K37_ALN_2M` (`cap=2M`) | 480 | 470 | 97.92% | 0 | 10 | 77.4s |
| `TRANS_V5_SAME_2M` (`cap=2M`) | 1,344 | 1,344 | 100.00% | 0 | 0 | 147.5s |
| `TRANS_V5_FLIP_2M` (`cap=2M`) | 1,344 | 1,344 | 100.00% | 0 | 0 | 101.5s |
| **TOTAL** | **437,696** | **437,686** | **99.9977%** | **0** | **10** | **573.2s** |

## Scope & Interpretation
- **Observed:** `437,686/437,696` (`99.9977%`) exact `NO`, `0` `SAT`, `10` `CAP` (all `10` `CAP` are `UNKNOWN`, not exclusions).
- **Exact exclusions within scope:** All `13,579` unique non-cyclic 3-stage catalog, exact C++ `std::shuffle` / `SHA256-CTR`, and Noita 2D `SetRandomSeed(x, y)` `B` permutations in `2-Class` Plain `K=27` (`[26..57]`), and 100% of `TRANS_V5_SAME`/`FLIP` (`2,688/2,688`) plus `470/480` of `3C_V5_K37_ALN`.
- **Revisit conditions:** Arbitrary/unknown unstructured `B`, alternative word-length/spacing rules (`max_wlen > 12`, `no_adj=False`), or remaining `10` `CAP` rules in `3C_V5_K37_ALN`.
