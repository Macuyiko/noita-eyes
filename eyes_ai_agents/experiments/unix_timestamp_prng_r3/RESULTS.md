# N1240 — 160M Unix Timestamp & Small-Int Sequential PRNG `(P0, B)` Sweep

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals; zero plaintext alignments.
- **Model:** Sequential PRNG-generated `(P0, B)` pairs (both `(P0, B)` and reversed `(B, P0)` for Plain R3 `K <= 37`, and `(P0, B)` for `OMIT_PREV` R3 `K <= 45`) tested across all `82` strides `s in 1..82` on `E1[1:25)`, `E4[1:21)`, and `W2[1:20)`.
- **PRNGs (5 exact C++/Petri implementations):**
  1. `PM_FLOOR`: Park-Miller 16807 (`floor(state * (i+1) / 2147483647)`)
  2. `PM_MOD`: Park-Miller 16807 (`state % (i+1)`)
  3. `MSVC_PLAIN`: MSVC `rand()` LCG (`214013*s + 2531011`, `(s >> 16) & 0x7FFF`)
  4. `MSVC_XOR12`: MSVC `rand()` LCG with Petri literal `seed ^ 12`
  5. `GLIBC`: glibc `rand()` LCG (`1103515245*s + 12345`)
- **Seed Ranges (`160,000,000` seeds per PRNG, `800,000,000` sequential deck pairs total):**
  - Small integers: `0 .. 9,999,999` (`10M`)
  - Unix timestamps: `2017-01-01` (`1483228800`) .. `2021-10-01` (`1633046400`) (`150M`)
- **Planted Calibration:** 100% exact recovery on synthetic 2020 Unix-timestamp plants for both Plain `K=27, s=35` (`seed=1600000102`) and `OMIT_PREV K=45, s=21` (`seed=1600000026`).

## Results (`99.9s` on 24 threads)
- **Plain `K <= 37`, both `(P0, B)` and `(B, P0)` (`5 PRNGs x 160M seeds x 2 orders x 82 s = 131.2B` triples):** `0` hits (`hit_seed = -1` across all 10 batches).
- **`OMIT_PREV K <= 45`, `(P0, B)` (`5 PRNGs x 160M seeds x 82 s = 65.6B` triples):** `0` hits (`hit_seed = -1` across all 10 batches).

## Exact Exclusion Scope
Excludes single-seed sequential Fisher-Yates `(P0, B)` (and `(B, P0)` for Plain) under the 5 listed PRNGs for `seed in [0, 10^7) U [1483228800, 1633046400)` with `E_1 = P0`, contiguous `K <= 37` (Plain) or `K <= 45` (`OMIT_PREV`), and `U0 = R^s`. Does not exclude `MT19937`/Python `random` timestamps, two independent seeds, `E_1 = P0 o R^s`, or non-contiguous slot maps.
