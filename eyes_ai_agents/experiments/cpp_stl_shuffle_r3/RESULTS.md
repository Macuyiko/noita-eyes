# N1246 — Authentic C++ STL Forward Fisher-Yates `std::random_shuffle` & `std::mt19937` R3 Sweeps

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Noita is built in MSVC C++ on Windows. C++98/11/14 `std::random_shuffle` uses **forward** Fisher-Yates (`for i=1..82: swap(a[i], a[rand()%(i+1)])`) rather than Python's backward Fisher-Yates, and C++11 `std::mt19937(seed)` uses Knuth's `1812433253` initialization rather than Python's `init_by_array`.
- **Planted Calibration:** Forward `MSVC rand()` 2020 timestamp (`seed=1600000025, s=35`) recovered `100%`.

## Results on `data/corpus.json`
1. **Part 1 — Sequential `(P0, B)` / `(B, P0)` Forward Fisher-Yates across `160M` seeds (`0..10M` + Unix `2017-01-01..2021-10-01`) x `5` PRNGs (`MSVC`, `MSVC seed^12`, `glibc`, `Park-Miller floor`, `Park-Miller mod`) x `82` strides:**
   - Plain `K <= 37` both `(P0, B)` and `(B, P0)` (`131.2B` triples): **`0` hits**.
   - `OMIT_PREV K <= 45` `(P0, B)` (`65.6B` triples): **`0` hits**.
2. **Part 2 — Arbitrary Unknown `P0 in S_83` + C++ `std::mt19937` (`default_seed=5489`, `0..50`, common ints, Noita CRC32) & Forward `std::random_shuffle` `B` (`388` unique `B` x `82` strides = `31,816` rules/regime, `95,448` total, full 4-map + 1-to-1 distinctness):**
   - `CPP_B_PLAIN_K27`: **`31,816 NO, 0 SAT, 0 CAP`** (`100.73s`)
   - `CPP_B_PLAIN_K37`: **`31,816 NO, 0 SAT, 0 CAP`** (`112.58s`)
   - `CPP_B_OMIT_K27`: **`31,816 NO, 0 SAT, 0 CAP`** (`219.51s`)
