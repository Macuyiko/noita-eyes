# N1566: Zero-Repeat 3-Block & 2-Block Non-Cyclic `U_0` Shuffles & Sequential PRNG `(U_0 = B_0, U_1 = B_1)` Pairs

## Pre-Registration & Setup
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, half-open intervals; previously exposed).
- **Model:** Arbitrary `P_0 in S_83`, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`, `no_adj=True`, `max_wlen=12`, `K=27`):
  1. **Part 1 — Zero-Repeat Block-Cyclic Non-Cyclic `U_0` (`0%` previously tested):**
     - **3-Block (`[0..26]->[27..53]->[54..80]->[0..26]`, `{81,82}` fixed/swapped)** with internal 27-card permutation `pi_27` (`id`, `rev`, `faro_out/in`, `mongean`, `rot_1..26`, `mul_a (gcd(a,27)=1)`, + 40 LuaJIT 2.1 27-shuffles = 87 unique `pi_27` x 2 tail modes) x all `43` catalog `B_space` (`7,482` Plain + `7,482` `OMIT_PREV`). Guarantees 100% zero self-repeats on `[0..26]` with non-cyclic `U_0 != R^s`!
     - **2-Block (`[0..40]->[41..81]->[0..40]`, `82` fixed)** with internal 41-card permutation `pi_41` (`123` unique `pi_41`) x all `43` catalog `B_space` (`5,289` Plain). Guarantees 100% zero self-repeats for all `K <= 41`!
  2. **Part 2 — Sequential PRNG Pairs `(U_0 = B_0, U_1 = B_1)` Drawn From ONE Seeded Stream:**
     - 7 PRNGs (`Noita LuaJIT 2.1`, `Park-Miller 16807`, `MT19937`, `PCG32`, `SplitMix64`, `xoshiro256**`, `Python random.Random`) x 472 seeds (`0..300`, constants, `FNV1a/DJB2` of 80 keywords) in BOTH `(B_0, B_1)` and `(B_1, B_0)` orders across Plain `K=27` (`6,608`), `OMIT_PREV K=27` (`6,608`), and Disjoint-Shifted `(R^{27} o B_0, B_1)` / `(B_0 o R^{27}, B_1)` (`6,608`).
- **Script:** `r3_dual_prng_u0_b_and_3block_shuf.py` (24-thread Numba).

## Planted Arbitrary-`P_0` Calibrations (`4/4` PASS)
- `CALIB 3BLOCK REV + FO`: `status=1`
- `CALIB 2BLOCK FARO + M0`: `status=1`
- `CALIB SEQ_LJ42 PLAIN`: `status=1`
- `CALIB SEQ_LJ42 OMIT_PREV`: `status=1`

## Results (`40,077` rules, `255.4s`)
| Group | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` | Time |
|---|---:|---:|---:|---:|---:|---:|
| `3BLOCK_U0_CAT43_PLAIN` | 7,482 | 7,482 | 100.00% | 0 | 0 | 15.4s |
| `3BLOCK_U0_CAT43_OMIT` | 7,482 | 7,482 | 100.00% | 0 | 0 | 63.8s |
| `2BLOCK_U0_CAT43_PLAIN` | 5,289 | 5,289 | 100.00% | 0 | 0 | 11.1s |
| `SEQ_PRNG7_PLAIN` | 6,608 | 6,608 | 100.00% | 0 | 0 | 28.6s |
| `SEQ_PRNG7_OMIT` | 6,608 | 6,608 | 100.00% | 0 | 0 | 82.8s |
| `SEQ_PRNG7_SHIFT27` | 6,608 | 6,608 | 100.00% | 0 | 0 | 28.8s |
| **TOTAL** | **40,077** | **40,077** | **100.0000%** | **0** | **0** | **255.4s** |

## Scope & Interpretation
- **Observed:** `40,077/40,077` (`100.0000%`) exact `NO`, `0` `SAT`, `0` `CAP`.
- **Exact exclusions within scope:** All tested 3-block (`7,482` Plain + `7,482` `OMIT_PREV`) and 2-block (`5,289` Plain) zero-repeat non-cyclic `U_0` deck shuffles paired with `CAT43` `B`, plus all `19,824` sequential-stream `(B_0, B_1)` PRNG pairs across 7 engines in Plain, `OMIT_PREV`, and `R^{27}`-shifted modes.
- **Revisit conditions:** Arbitrary unstructured `(U_0, U_1)` pairs, `>=3`-class models, or relaxed `no_adj=False`.
