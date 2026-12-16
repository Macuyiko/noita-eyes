# C++11 std::minstd_rand (a=48271), MSVC 30-Bit std::random_shuffle & B-Independent P0 Screen (N1265)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Part 1 — C++11 `std::minstd_rand` (`a=48271`) & Visual Studio 2015–2019 30-bit `std::random_shuffle` (`((rand()<<15)|rand()) % (i+1)`):**
  - Scope: `160,000,000` seeds (`0..10M` + Unix timestamps `2017-01-01..2021-10-01`) x `4` PRNGs (`MINSTD48271_FWD`, `MINSTD48271_BWD`, `MSVC30_FWD`, `MSVC30X12_FWD`) x `82` strides (`E1/E4/W2` zero-alignment filter):
    - Plain `K<=37` `(P_0, B)` & `(B, P_0)` + `OMIT_PREV K<=45` `(P_0, B)` = **`157.4 BILLION` triples** in `69.3s`.
  - Planted Calibration: 2020 `MINSTD_48271_FWD` timestamp `1600000250`, `s=35` -> **recovered 100%**.
  - Real-Corpus Result: **`0` hits** across all `157.4B` triples (bringing cumulative verified PRNG timestamp triples to **`1.27 TRILLION`** with `0` hits).
- **Part 2 — `B`-Independent Initial-Deck `P_0` Opening Screen (`14,017` unique `P_0` decks x `3` slot layouts):**
  - Exploits `pos 1..6` across `E1/E4/W2/W3` *before* the first space (zero dependence on `B in S_83`!), covering seeds `0..1000` + `30` magic ints + `80` Noita/Finnish keywords across `8` PRNGs (`PM16807` floor/mod, `MSVC` plain/`seed^12`, `glibc`, `minstd48271`, `C++11 mt19937`, `Python MT19937`, FWD & BWD) and `3` slot layouts (`SP0_A1`, `A0_SP26`, Petri `F15` `ASCII-32`).
  - Result: `39` numeric `SP5` survivors + `8` numeric `NOSP` survivors (`0` coherent English/Finnish opening word pairs; all 39 inspected directly).
