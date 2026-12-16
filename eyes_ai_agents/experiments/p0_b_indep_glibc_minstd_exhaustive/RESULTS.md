# 100% Exhaustive glibc (2^31) and C++11 std::minstd_rand 48271 (2^31 - 2) B-Independent P0 Screen (N1285)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Extends `N1283` (`100%` of Park-Miller `16807`) to **100.0000%** of the entire 31-bit state space of two more major C/C++/Petri PRNGs — completely independently of `B` (valid for any arbitrary unknown secret `B in S_83`), automatically covering every possible seed, timestamp, hash, and warm-up step count:
  1. `glibc` / ANSI C LCG (`st = (1103515245 * st + 12345) & 0x7fffffff`, `st % (i+1)`, Petri `F7 GetRandomSeed()`): ALL `2^31 = 2,147,483,648` states (`BWD` & `FWD`).
  2. `C++11 std::minstd_rand` (`st = (48271 * st) % 2147483647`): ALL `2^31 - 2 = 2,147,483,646` states in BOTH `mod` draw (`st % (i+1)`) and `float-floor` draw (`BWD` & `FWD`).
- **Total Unique `P_0` Decks Screened:** `12,884,901,880` (`12.88B`), each tested under Plain `R^s` & exact `OMIT_PREV` `R^s` across `3` layouts (`SP0_A1`, `A0_SP26`, `ASCII-32`) and `shift_t0 in {0, 1}` on pre-first-space opening `pos 1..6` (`F4`, `F1+F2`, `F2+p6`).
- **Mandatory Planted Calibrations (High 31-bit States):**
  - `GLIBC_BWD` (`st = 1,876,543,210`): `found = True`
  - `MINSTD_MOD_BWD` (`st = 1,912,345,678`): `found = True`
  - `MINSTD_FLR_FWD` (`st = 1,765,432,109`): `found = True`
- **Results (`942.2s` total on 24 threads):**

| Exhaustive PRNG Sweep (100% State Space) | States | Total Hits | Breakdown (`code`) | Time |
|---|---:|---:|---|---:|
| `EXHAUSTIVE_GLIBC_BWD` | 2,147,483,648 | 15 | `{12: 8, 112: 5, 2: 1, 102: 1}` (`F4=0`) | 98.97s |
| `EXHAUSTIVE_GLIBC_FWD` | 2,147,483,648 | 15 | `{12: 7, 112: 8}` (`F4=0, F2+p6=0`) | 92.01s |
| `EXHAUSTIVE_MINSTD_MOD_BWD` | 2,147,483,646 | 10 | `{12: 3, 112: 5, 2: 1, 4: 1}` | 135.63s |
| `EXHAUSTIVE_MINSTD_MOD_FWD` | 2,147,483,646 | 14 | `{12: 7, 112: 5, 2: 1, 102: 1}` (`F4=0`) | 182.38s |
| `EXHAUSTIVE_MINSTD_FLR_BWD` | 2,147,483,646 | 16 | `{12: 8, 112: 7, 4: 1}` | 201.52s |
| `EXHAUSTIVE_MINSTD_FLR_FWD` | 2,147,483,646 | 12 | `{12: 6, 112: 6}` (`F4=0, F2+p6=0`) | 231.69s |
| **Total** | **12,884,901,880** | **82** | **0 coherent openings** | **942.2s** |

- **Direct Inspection of Highlights:** Both `F4` hits decode gibberish (`spars`/`spokev` with `W3[6]=u, E3[6]=h`; `naked`/`naitar` with `W3[6]=u, E3[6]=c`); all `F2+p6` hits decode non-words (`shrinc`, `saniti`, `superz`, `sumpsu`); highlight double-space hits (`all_`/`also_`, `for_`/`folk_` with garbage `sh=1` headers `[17],u,[68],h`, `who_`/`when_`) show random headers and match expected random collision noise (`~13.7` hits per `2.15B` states).
- **Exact Exclusion Scope:** Excludes **100%** of `glibc` LCG and `std::minstd_rand` (`48271`, mod & float-floor) Fisher-Yates (`BWD` & `FWD`) initial decks `P_0` under Plain `R^s` or `OMIT_PREV` `R^s` opening (`SP0_A1`, `A0_SP26`, `ASCII-32`; `shift_t0 in {0, 1}`) with standard `F4`/`F1+F2`/`F2+p6` openings for **any** arbitrary unknown `B in S_83`.
- **Revisit Condition:** Reopen only for symmetric shorter-`W2` openings (`W2[3]=SP`, `W2[4]=SP`, `E1[5]=SP`) over the full 31-bit state space, non-`R^s` opening steps, or non-standard alphabets.
