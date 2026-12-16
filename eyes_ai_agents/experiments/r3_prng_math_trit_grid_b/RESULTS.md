# N1244 — Extended `729`-`B` Arbitrary-Deck Sweep (PRNG-Seeded `B`, Power/Exp/DLog, 2D Grids, Base-3/4-Trit)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`openD`, `remW/remE`, `FastH5+E1`, full 4-map `H5+W1S+H1+H6` with strict 1-to-1 slot distinctness, `300k` node cap).
- **Catalog (`729` brand-new unique non-abelian `B in S_83` tested with ARBITRARY UNKNOWN `P_0 in S_83`, `59,778` rules per regime, `179,334` total):**
  1. All `40` power maps `x^e mod 83` (`gcd(e, 82)=1, e>=3`).
  2. All `40` primitive-root discrete exponentials (`0->0` & `0->82`) and `40` discrete logs mod `83`.
  3. Extended rectangular grid transposes `PILES_k` (`k=10..41`, fwd/rev/inv), plus snake/boustrophedon and 90-degree rotations (`cols=5..17`).
  4. Base-3 / 4-trit (`0..80 + {81, 82}`) digit permutations, swaps, complement-reverse, and trit-Gray code.
  5. PRNG-shuffled `B` permutations with arbitrary unknown `P_0 in S_83` (`Python MT19937`, `Park-Miller 16807` floor/mod, `MSVC rand` plain & `seed^12`, `glibc rand`) across `51` integer seeds (`0..30, 33, 42, 69, 83, 100, 123, 256, 314, 420, 512, 666, 777, 1000, 1234, 1337, 2018..2021, 31415, 123456`) and `31` Noita/Petri keywords (Python string seed + CRC32/DJB2).
- **Planted Calibration:** Arbitrary random `P_0` + `PY_KW_noita` `B`, `R35`, `K=27` recovered `100%` (`709` nodes, `27` leaves).

## Results on `data/corpus.json` (`179,334` rules total)
- `EXT_B_PLAIN_K27` (unrestricted): **`59,778 NO, 0 SAT, 0 CAP`** (`133.86s`, `468.00M` nodes)
- `EXT_B_PLAIN_K37` (prose `no_adj, maxw=12`): **`59,778 NO, 0 SAT, 0 CAP`** (`129.38s`, `543.72M` nodes)
- `EXT_B_OMIT_K27` (prose `no_adj, maxw=12`): **`59,777 NO, 0 SAT, 1 CAP`** (`265.73s`, `1,061.52M` nodes)
