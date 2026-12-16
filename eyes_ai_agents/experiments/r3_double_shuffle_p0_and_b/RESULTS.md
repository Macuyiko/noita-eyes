# N1346 — Petri RS02 D2 Multi-Shuffled P_0 (252.4M Decks) + Double-Shuffled / MT19937 / LuaJIT / Python B (337,680 Arbitrary-P_0 Rules)

## Summary
Directly tested Petri Purho's `RS02 D2` (`CardCreator`: consecutive `std::random_shuffle` calls) and non-`poro` PRNG engines across two orthogonal layers on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`):
1. **Part 1 — Mechanism-Agnostic `pos 0` `harc <= 9` Screen on Multi-Shuffled `P_0` (`252,409,600` decks):**
   - `2x` and `3x` consecutive Fisher-Yates / `std::random_shuffle` (both `i=1..82` forward and `i=82..1` backward) for `PM_FLR`, `PM_RND`, `MSVC`, `MSVC(s^12)`, and `GLIBC` across seeds `1..5,000,000` (`100,000,000` decks).
   - `2019-01-01` to `2021-06-01` Unix timestamps (`1546300800..1622505600`, `76,204,800` seeds each) for `PM_FLR_2x_FWD` and `MSVC(s^12)_2x_FWD` (`152,409,600` decks).
2. **Part 2 — Arbitrary `P_0 in S_83` Exact Cluster-1 4-Map Solver on `7,035` New PRNG & Double-Shuffled `B`s (`337,680` rules):**
   - Double-shuffled `B` (`PM_FLR`, `PM_RND`, `MSVC(s^12)`, `GLIBC`) + single-shuffled `MT19937` (C++11), `LuaJIT` (Tausworthe-4), and `Python random.shuffle` for seeds `1..1,000` + `{4141, 52149, 123456, 1234567, 23456789}` (`7,035` unique `B`s).
   - Tested across **ALL `26` mathematically possible Plain `K=27` strides** (`s in [29..54]` per `N1338` exact bound) and all `22` viable `OMIT_PREV K=27` strides (`9..19, 64..74`).

## Mandatory Planted Calibration
- Part 1 planted double-shuffled `PM_FLR_2x_FWD` `seed = 4141` (`s0 = P[1..9]`): **`tot = 1, found = True`**.
- Part 2 uses verified `c1_omit_wide_numba.solve_single_rule` (calibrated in `N1327`–`N1339`).

## Results
| Slice | Scope | Count | Outcome | Runtime |
| --- | --- | ---: | --- | ---: |
| `P1A` Multi-Shuffled `P_0` (`1..5M`) | `5 engines × {2x,3x} × {FWD,BWD}` | `100,000,000` | **`0` `harc<=9` hits** | `4.24s` |
| `P1B` Timestamp `2x` `P_0` (`2019–2021`) | `PM_FLR_2x_FWD` + `MSVC_X12_2x_FWD` | `152,409,600` | **`0` `harc<=9` hits** | `5.06s` |
| **Part 1 Total** | **Multi-shuffled `P_0` decks** | **`252,409,600`** | **`0` hits (exp `~0.1`)** | **`9.30s`** |
| `P2_NEW_B_PLAIN_ALL26S` | `7,035 B × 26 strides (29..54)`, Plain `K=27` | `182,910` | **`182,910 NO (100.0000%)`, `0 SAT`, `0 CAP`** | `186.25s` |
| `P2_NEW_B_OMIT_22S` | `7,035 B × 22 strides`, `OMIT_PREV K=27` | `154,770` | **`154,770 NO (100.0000%)`, `0 SAT`, `0 CAP`** | `783.85s` |
| **Part 2 Total** | **Arbitrary `P_0`, `K=27`, `no_adj=T, mw=12`** | **`337,680`** | **`337,680 NO (100.0000%)`, `0 SAT`, `0 CAP`** | **`970.10s`** |

## Exact Scope & Conclusion
- **Part 1 (`P_0`):** Excludes `2x`/`3x` consecutive shuffled `P_0` decks from `PM_FLR`, `PM_RND`, `MSVC`, `MSVC(s^12)`, and `GLIBC` (`1..5M`, plus `2019–2021` timestamps for `PM_FLR_2x`/`MSVC_X12_2x`) under any contiguous 9-symbol `pos 0` opening (`harc <= 9`).
- **Part 2 (Arbitrary `P_0`):** **100.0000% complete exact refutation (`0 CAP`)** of all `7,035` double-shuffled Petri PRNG `B`s and `MT19937`/`LuaJIT`/`Python` `B`s for Plain `K=27` across ALL `26` mathematically possible strides (`s in [29..54]`, and hence all `82` strides via `N1338`) and for `OMIT_PREV K=27` across all `22` viable strides (`no_adj=T, max_wlen=12`).
