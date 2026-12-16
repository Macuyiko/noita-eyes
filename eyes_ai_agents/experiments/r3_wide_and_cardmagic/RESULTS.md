# N1238 — Wide Plain & OMIT_PREV R3 (K=42..52) and Card-Magic / Double-Shuffle / XOR / Cut-Shuffle Arbitrary-Deck Cluster-1 Sweeps

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; zero-based, header-inclusive, half-open intervals).
- **Prior exposure:** All 1,036 corpus symbols previously exposed.

## Part 1 — Untested Wide-Alphabet Plain & OMIT_PREV R3 (`K = 42, 45, 48, 52`)
- **Solver:** 24-thread Numba Cluster-1 exact bitmask solver (`openD`, `remW/remE`, `FastH5 + E1[25:29,33:37)`, `z=1`-first branching, prose spacing `no_adj=True, max_wlen=12`, full 4-map `H5+W1S+H1+H6` with 1-to-1 slot distinctness, `node_cap=300,000`).
- **Calibration:** Both planted arbitrary-deck `OMIT_PREV` witnesses recovered `status=1`: `K=45 s=17 MONGEAN_0` (`757` nodes, `9` leaves) and `K=52 s=34 FARO_OUT` (`410,565` nodes, `2.02s`).
- **Results on `data/corpus.json` (`43` flagship `B` x `82` strides = `3,526` rules per width):**
  - `WIDE_PLAIN K=42`: `NO=3,525, SAT=0, CAP=1` (`54.6s`).
  - `WIDE_PLAIN K=45`: `NO=3,523, SAT=0, CAP=3` (`33.6s`).
  - `WIDE_PLAIN K=48`: `NO=3,521, SAT=0, CAP=5` (`62.5s`).
  - `WIDE_PLAIN K=52`: `NO=3,515, SAT=0, CAP=11` (`120.1s`).
  - `WIDE_OMIT K=42`: `NO=2,466, SAT=0, CAP=1,060` (`167.6s`).
  - `WIDE_OMIT K=45`: `NO=868, SAT=0, CAP=2,658` (`206.6s`).
  - `WIDE_OMIT K=48`: `NO=382, SAT=0, CAP=3,144` (`224.0s`).
  - `WIDE_OMIT K=52`: `NO=182, SAT=0, CAP=3,344` (`239.1s`).

## Part 2 — Brand-New Card-Magic, 2-Step Composite, XOR, and Independent Cut-Shuffle `B` Catalog (`K = 27`, Plain R3, Unrestricted Spacing)
- **Catalog (`327` unique `B` permutations not in `ops.json`):** Gilbreath shuffles (`c=10..73` step 3 + inverses), Overhand chunk reversals (`k=3..25` + inverses), 2-step composite shuffles `B1 o B2` across `14` flagship shuffles (e.g., `FARO^2`, `MONGEAN^2`, `FARO o REV`, `MONGEAN o FARO`), `XOR64_k` (`k=1..63`), `BITREV64`, and `SORT_XOR_k`.
- **Results (`openD + remW + remE + FastH5 + E1` + full 4-map 1-to-1 distinctness):**
  - `CARDMAGIC_DOUBLE_XOR K=27` (`327 B x 82 s = 26,814` rules): `NO=26,791, SAT=0, CAP=23` (`91.6s`).
  - `INDEP_CUT_SHUFFLE K=27` (`B o R^c` & `R^c o B` for `c=1..82` independent of `s`, across `MONGEAN_0, FARO_OUT, MILK_FWD, PILES_3_FWD` x `23` key strides = `15,088` rules): `NO=15,059, SAT=0, CAP=29` (`43.1s`).

## Revisit Condition
All `CAP` rules (`20/14,104` wide Plain; `10,206/14,104` wide `OMIT_PREV`; `52/41,902` card-magic/cut-shuffle) remain `UNRESOLVED`. Wider `K >= 53`, arbitrary unknown `B in S_83`, and non-R3 families remain open.
