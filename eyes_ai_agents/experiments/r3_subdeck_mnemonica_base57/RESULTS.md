# Sub-Deck (m=26..82), Exact Tamariz Mnemonica-52, Base-5/Base-7 & Row-39 B Sweep (N1263)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model & Catalog (`748` brand-new unique non-cyclic `B` permutations, disjoint from the 43-B catalog, with ARBITRARY UNKNOWN `P_0 in S_83`):**
  1. **Sub-deck shuffles** on `m in {26, 27, 28, 32, 39, 41, 42, 52, 54, 64, 80, 81, 82}` (`FARO_OUT/IN`, `MONGEAN_0/1`, `MILK`, `PILES_3/4/5`, `REV`) embedded at prefix `0..m-1`, slot-0-fixing `1..m` (`B(0)=0`), and suffix `83-m..82` (covering row-width `39`, 52-card deck, alphabet `27`, and `B(0)=0` on `1..82`).
  2. **Exact Tamariz Mnemonica 52-card stack** (`docs/RS02_creator_code_other.md` `E1`, `MemoBinTester/workdir/mnemonica.txt`) in 4 suit orders (`CHDS, SHDC, CDHS, SDHC`) × suit-major/rank-major × `{0..51, 1..52, 31..82, reversed, tiled-83}`.
  3. **Base-5 eye-digit (`25*d0 + 5*d1 + d2`) & Base-7 (`q*7 + r`) & Row-39** permutations on `0..82` (plus inverses).
- **Planted Calibration:** Random `P_0 in S_83`, `MNEM52_CHDS_SM_0 + R^35, K=27` -> **recovered `status=1`** (`590` nodes, `3` leaves).
- **Real-Corpus Results (`200,464` total rules):**
  1. `SUB_MNEM_B57_PLAIN_K27` (`61,336` rules): **`61,336 NO, 0 SAT, 0 CAP`** (`55.20s`).
  2. `SUB_MNEM_B57_PLAIN_K37` (`61,336` rules): **`61,187 NO, 0 SAT, 149 CAP`** (`165.61s`).
  3. `SUB_MNEM_B57_OMIT_K27` (`61,336` rules): `60,834 NO, 21 loose SAT (s=1..5), 481 CAP` (`147.24s`). **All `21` loose hits strictly verified** under full 4-map + 1-to-1 distinctness + `W1[63:93)` `OMIT_PREV` replay (`5M` cap): **`0` strict hits** (`18` refuted `status=0`, `3` hit `5M` cap at `0` strict hits over `~4M` leaves).
  4. `SUB_MNEM_B57_OMIT_K37_VIABLE` (`748 B x 22` lag-viable strides `{9..19, 64..74}` = `16,456` rules, `500k` cap): **`16,456 NO, 0 SAT, 0 CAP`** (`219.52s`).
- **Conclusion:** **`0` strict hits** across all `200,464` Sub-Deck / Mnemonica-52 / Base-5 / Base-7 / Row-39 `B` rules (`633` caps remain unresolved).
