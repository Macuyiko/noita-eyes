# B-Independent 160M-Seed P0 Screen Across 6 Modern/Game-Dev PRNG Families (1.92B Decks) (N1301)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Extends `B`-independent `P_0` screening (valid for **any** arbitrary unknown secret `B in S_83`, crossing **50.2 billion** cumulative `B`-independent `P_0` decks) to `6` widely used modern/game-dev/stdlib PRNG families (`160M` seeds `0..10M` + Unix `2017-01-01..2021-10-01` x `BWD` & `FWD` = `1.92B` unique decks), covering Plain & `OMIT_PREV` `R^s`, `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`), `shift_t0 in {0, 1}`, and **both** standard (`F2`, `F4`) **and** symmetric (`W2_SP3`, `W2_SP4`, `E1_SP5`) openings:
  1. `Mulberry32` (popular 32-bit JS/indie/C++ PRNG)
  2. `Lua 5.4` exact `xoshiro256**` (`math.randomseed(s, 0)` with 16 warm-up steps)
  3. `xoshiro128++` seeded via `SplitMix64` (modern C++/Rust `SmallRng` family)
  4. `xorshift64*` (Marsaglia/Vigna 64-bit)
  5. `Knuth MMIX` 64-bit LCG (`6364136223846793005*x + 1442695040888963407`)
  6. `Musl libc` 64-bit LCG (`6364136223846793005*x + 1`, `>> 33`)
- **Mandatory Planted Calibration:**
  - `LUA54_XOSHIRO256**` seed `1600000777` (`W2_SP4`): recovered **`found = True`**.
- **Results (`169.2s` total on 24 threads; `1,920,000,000` unique decks):**

| PRNG (`160M` seeds/dir) | `BWD` Strong | `FWD` Strong | Time |
|---|---:|---:|---:|
| `MULBERRY32` | 0 | 1 | 36.05s |
| `LUA54_XOSHIRO256**` | 3 | 5 | 34.64s |
| `XOSHIRO128++ (SM64)` | 2 | 1 | 28.27s |
| `XORSHIFT64*` | 0 | 3 | 25.10s |
| `KNUTH_MMIX64` | 3 | 3 | 23.40s |
| `MUSL_LCG64` | 2 | 3 | 21.77s |
| **Total (`1.92B` decks)** | **10** | **16** | **169.23s** |

- **Direct Inspection:** `F4 = 0`, `E1_SP5 = 0`, single `code 2` hit (`MUSL_LCG64_BWD st=1494795140`: `she_/shiel_` non-word), and all `25` double-space hits decode out-of-alphabet symbols immediately post-word -> **`0` coherent openings**.
- **Exact Exclusion Scope:** Excludes all `6` listed PRNG families (`BWD` & `FWD`, seeds `0..10M` + Unix `2017-01-01..2021-10-01`) under Plain & `OMIT_PREV` `R^s` standard/symmetric openings (`3` layouts, `shift_t0 in {0, 1}`) for **any** arbitrary unknown `B in S_83`.
- **Revisit Condition:** Reopen only for `100%` exhaustive `2^32` `Mulberry32`, non-`R^s` opening steps, `pos 0` non-`R^s` step, or non-standard alphabets.
