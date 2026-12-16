# N1234 — Zero-Alignment Seeded Keyword & Petri-PRNG 9-Panel Screens (R3, OMIT_PREV, Model-7, Naugam)

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; both body `pos 1:` = 1,027 symbols and full `pos 0:` = 1,036 symbols tested).
- **Prior exposure:** All 1,036 corpus symbols previously exposed. Zero plaintext alignments or cribs assumed.

## Model & Scope
Tests whether a deterministic PRNG-seeded or keyword-seeded starting deck `P0` (and paired trigger permutation `B` or catalog `B`) reproduces the full 9-panel Eyes corpus under:
1. **Keyword/Lore/Integer Paired-`(P0, B)` Screen (`16,083` pairs):**
   - Deck/trigger generators: Python MT19937 (`mt_str`), Park-Miller Fisher-Yates (`pm_fy`), Park-Miller swap (`pm_sw`) seeded via CRC32, FNV-1a, DJB2, SHA-256 over Noita lore/Finnish/English keywords plus integers `0..5000`.
   - Tested on Plain R3 (`K=41`), wide `OMIT_PREV` R3 (`K=63`, body & full), Model-7 `WORD_POS_RESET` (`K=41, 63`), plus `1,582` keyword/integer decks x all `6,724` `(D, S)` pairs (`10.64M` keys) for Naugam (`K=41`, body & full).
2. **Exact Petri Purho PRNG Screen (per `docs/RS02_creator_code_poro.md` & `RS02_creator_code_other.md`):**
   - `14` exact generator modes: Park-Miller `16807` (Schrage `127773/2836`, `double` seed, `4.656612875e-10`) with inclusive floor & pre-2014 `+0.5` rounding, backward/forward Fisher-Yates, x1 and x2 shuffles; MSVC LCG (`214013*s + 2531011`, `(s>>16)&0x7FFF`) with literal `seed^12` precedence quirk and plain `seed`, x1 and x2 shuffles; glibc LCG (`1103515245*s + 12345`) x1 and x2 shuffles.
   - `1,024` seeds (special Petri/human constants `1234, 1234567, 4141, 52149, 3141596, 1337, 31337, 2018..2021, 16807, 7919, ...` plus `0..1000`) x `14` modes = `14,336` decks x `43` catalog `B` x `82` strides (`50.6M` keys x 2 models x 2 framings) + `500 x 14 x 6,724 = 47.1M` Naugam keys (`K=45`).

## Calibration & Results
- **Planted controls:** All planted witnesses recovered `100%` (`1027/1027` across all 9 panels for keyword/paired-`B` controls; `99/99` on E1 for Park-Miller seed `1234` `OMIT_PREV K=63`).
- **Real Eyes corpus:** **0 full hits** in both screens.
  - Keyword/paired-`B` max depths: `19` (Plain R3 `K=41`), `57` (`OMIT_PREV K=63`), `65` (Model-7 `K=63`), `23` (Naugam `K=41`).
  - Petri PRNG max E1 depths: `26/99` (Plain R3 `K=45`), `75/99` (`OMIT_PREV K=63`), `29/99` (Naugam `K=45`).

## Revisit Condition
Only the listed PRNG algorithms, shuffle directions, seed ranges, and parameter grids are excluded. Unsearched seeds (e.g. arbitrary `time(NULL)` timestamps), different shuffle implementations, or arbitrary hand-built decks remain open.
