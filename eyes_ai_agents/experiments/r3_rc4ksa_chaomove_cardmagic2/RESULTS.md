# N1250 — `825`-`B` RC4-KSA / Triple-Cut / Pile-Order / Recursive-Chunk / Xorshift & Chaocipher-Move `U0` Sweeps

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`openD`, `remW/remE`, `FastH5+E1`, full 4-map `H5+W1S+H1+H6` with strict 1-to-1 distinctness, prose spacing `no_adj, max_wlen=12`, `300k` cap).
- **Part 1 (`825` brand-new unique non-abelian `B in S_83` with ARBITRARY UNKNOWN `P_0 in S_83`, `67,650` rules/regime, `202,950` total):**
  1. `RC4 KSA mod 83` (1-pass & 2-pass + alpha-indexed) across `85` Noita/Petri/Finnish/English keywords and ints.
  2. 3-packet Charlier / triple-cut shuffles (`15` cut pairs x `5` non-cyclic stackings x `8` packet reversals).
  3. All `3!` (`6`) and `4!` (`24`) pile-reassembly orders (forward & reversed piles).
  4. Increasing-packet (`1..12`), decreasing-packet (`12..1`), recursive binary split-interleave/reverse, and Australian under-down/down-under shuffles.
  5. `xorshift32` and `splitmix64` PRNG-shuffled `B`s across `34` integer seeds.
  - **Planted Calibration:** `RC4_1_noita` `B` + arbitrary `P_0` (`R35`, `K=27`) recovered in `99` nodes.
- **Part 2 (`20,992` Chaocipher-style fixed-step `U0 = R^s o move(a->b)` & `move(a->b) o R^s` rules):**
  - `8` card moves (`1->41`, `0->41`, `2->41`, `1->42`, `1->82`, `0->82`, `82->41`, `41->0`) x `82` strides x `2` orders x `16` flagship `B` at Plain `K=27`.
  - **Planted Calibration:** `R1 o MV_1_41 + MONGEAN_0` (`K=27`) recovered in `1,530` nodes.

## Results on `data/corpus.json` (`223,942` total arbitrary-deck rules)
- `NEWB2_PLAIN_K27` (`67,650` rules): `67,646 NO, 0 SAT, 4 CAP` (`46.16s`)
- `NEWB2_PLAIN_K37` (`67,650` rules): `67,623 NO, 0 SAT, 27 CAP` (`118.14s`)
- `NEWB2_OMIT_K27` (`67,650` rules): `67,485 NO, 0 SAT, 165 CAP` (`216.93s`)
- `CHAO_MOVE_U0 K=27` (`20,992` rules): **`20,992 NO, 0 SAT, 0 CAP`** (`27.03s`)
