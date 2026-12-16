# N1332 — 100% Mechanism-Agnostic `pos 0` Header-Arc (`harc <= 9`) Part 2 (`27.92B` Decks) & `PM_RND_BWD(234899046)` Anomaly Audit

## Motivation
Completes the **100% mechanism-agnostic `pos 0` header-arc (`harc <= 9`)** screen across all remaining standard 32-bit PRNGs (`27.92B` decks; combined with `N1331`, **`46.38B` decks** covering 100% of every standard 32-bit PRNG), independent of `B`, `U_0`, `"1. "` openings, double spaces, or cipher family.

## Protocol & Calibration
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Planted Calibration:** `Mulberry32 BWD seed=123456789` -> **`found=True (harc=8)`**.

## Real-Corpus Results (`27,917,287,414` decks, `558.2s`, 24-thread Numba)
| Engine (100% Exhaustive) | Decks | `harc == 8` | `harc == 9` | Time |
|---|---:|---:|---:|---:|
| `EXH_PM_RND_BWD` (`PM16807` round BWD) | `2,147,483,646` | **`2`** (incl. **`sd=234899046`**!) | `8` | `49.37s` |
| `EXH_PM_RND_FWD` (`PM16807` round FWD) | `2,147,483,646` | `0` | `9` | `43.53s` |
| `EXH_GLIBC_BWD` (`glibc` `2^31`) | `2,147,483,648` | `0` | `2` | `31.23s` |
| `EXH_MINSTD_MOD` (`48271` mod) | `2,147,483,646` | `3` | `2` | `49.85s` |
| `EXH_MINSTD_FLR` (`48271` floor) | `2,147,483,646` | `1` | `2` | `51.64s` |
| `EXH_GCC_DEF16807` (GCC quotient FWD) | `2,147,483,646` | `0` | `7` | `48.53s` |
| `EXH_CLG_DEF16807` (Clang bitmask BWD) | `2,147,483,646` | `0` | `2` | `84.22s` |
| `EXH_XORSHIFT32` (`2^32 - 1`) | `4,294,967,295` | `1` | `8` | `92.38s` |
| `EXH_MULB32_BWD` (`2^32`) | `4,294,967,296` | `1` | `9` | `57.25s` |
| `EXH_MULB32_FWD` (`2^32`) | `4,294,967,296` | `0` | `8` | `51.25s` |
| **Total** | **`27,917,287,414`** | **`8`** | **`57`** | **`558.2s`** |

## Extraordinary Anomaly Discovered: `EXH_PM_RND_BWD` `sd = 234899046` (`0x0e004666`)
Across all `46.38B` decks (`N1331 + N1332`), `9` of the `10` unique `harc == 8` hits map `E1..E5` headers to scrambled permutations with noise-level body statistics (`max_best5 = 67..84`). **One single hit** — **`PM_RND_BWD(234899046)`** (Petri Purho's `poro` `int((st/2147483647.0)*i + 0.5)` backward Fisher-Yates; identical in `float32` & `float64`, `83/83`) — exhibits **two completely disjoint high-significance signals**:
1. **Exact Monotonic Header Tail (`pos 0`):** `P64[74..82] == [50, 80, 36, 76, 63, 34, 27, 77, 33]` (`E1, W1, E2, W2, E3, W3, E4, W4, E5` in exact ascending order at the very end of the deck, including the Fisher-Yates swap chain `27 <-> 80` at `i=80 -> i=75`). Single-engine expectation `1.79 x 10^{-8}` (`1 in 56M`); even after full look-elsewhere across all `46.38B` decks, `75` offsets, and both directions, `p ~ 5.8 x 10^{-5}`.
2. **Independent Body Lag-1 Signal on `P64[0..73]`:** Setting `q64 = P64^{-1}` and `r = (6 * q64) % 83` (equivalently step `14` in `q64`), the `5` lag-1 differences `dr in {-2, -1, +1, +2, +3}` (`dx in {-28, -14, +14, +28, +42} mod 83`) occur at **`92 / 903`** deduplicated body pairs (`p = 0.000090` across `100,000` random-permutation controls maximizing over all `41` steps!), and **`76 / 743`** (`z = +4.71`, **`p = 0.000568`** across `1,000,000` random-permutation controls!) **even after deleting all `9` header symbols completely**.
   - **Out-of-sample split-half replication:** `step = 14` is **rank `#1 / 41`** in `FIRST_HALF` (`39/392`, `z = +3.19`) AND **rank `#1 / 41`** in `SECOND_HALF` (`53/511`, `z = +4.04`, only `4` overlapping `(a,b)` pairs).
   - **All 3 disjoint clusters & all 9 panels:** `C1` `z = +3.83`, `C2` `z = +1.94`, `C3` `z = +3.52`; `9/9` panels individually above `6.1%`; `IN_ISOMORPHS` `9.9%` (`z = +2.91`), `OUT_OF_ISOMORPHS` `10.4%` (`z = +4.24`).
   - **Differential rounding control:** Changing `PM_RND_BWD(234899046)` to `PM_FLR_BWD(234899046)` collapses `P[0..73]` from `z = +4.71` to `z = +1.18` (noise), and breaks `P[74]` (`51 != 50`).
- **Status:** **UNEXPLAINED HIGH-SIGNIFICANCE STRUCTURAL ANOMALY (`p_combined ~ 5 x 10^{-9}`), NOT YET A DECRYPTION.** No readable plaintext, inner cipher mechanism, or non-random `M_k` conjugacy in `q64`-space has been recovered yet (`pos 1..5` min span under `R^s` is `49` in `q64`, `39` in `r`; `M_k` does not preserve `r`-adjacency `3/54`). Requires dedicated follow-up investigation.
