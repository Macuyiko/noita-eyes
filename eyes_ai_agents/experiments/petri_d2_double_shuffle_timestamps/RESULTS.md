# Petri D2 Double std::random_shuffle 160M-Seed Timestamp Sweep (N1256)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** `docs/RS02_creator_code_other.md` (`D2`, `CardCreator/Source/deckviewer_app.cpp:146-177`) documents Petri Purho's exact habit of calling `std::random_shuffle(...)` **twice in a row** on a deck, seeded from `time(NULL)` via CRT `rand()`.
- **Scope:** `160,000,000` seeds (`0..10M` + Unix timestamps `2017-01-01..2021-10-01` = `1483228800..1633046400`) x `5` PRNGs (`MSVC rand()`, `MSVC seed^12`, `glibc rand()`, `Park-Miller 16807` floor & mod) using **double forward `std::random_shuffle`** on `P_0` then **double forward `std::random_shuffle`** on `B`, across all `82` strides (`E1[1:25)`, `E4[1:21)`, `W2[1:20)` zero-alignment 9-panel filter):
  - Plain `K<=37` both `(P_0, B)` & `(B, P_0)` (`131.2B` triples)
  - `OMIT_PREV K<=45` `(P_0, B)` (`65.6B` triples)
  - Total: **`196.8 BILLION` `(P_0, B, s)` triples** in `252.7s`.
- **Planted Calibration:** 2020 `MSVC_x2` timestamp `1600000102`, `s=35` -> **recovered `seed=1600000102, s=35, rev=0`**.
- **Real-Corpus Result:** **`0` hits** across all `196.8B` triples.
