# N1243 — Non-`R^s` `(U0, U1)` Shuffle Pairs, Affine `U0`, and All 56 Relative Contiguous Offsets

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`openD`, `remW/remE`, `FastH5+E1`, full 4-map `H5+W1S+H1+H6` with strict 1-to-1 slot distinctness, `300k` node cap).

## Planted Calibrations (100% Recovery)
1. Non-`R^s` pair `(FARO_OUT, MONGEAN_0)` `K=27`: `status=1` (`284` nodes, `14` leaves).
2. Relative contiguous offset `off=27` (`TRIG={0}, ORD={27..52}`, e.g. lowercase `a-z` after uppercase `A-Z`) `R17 + MONGEAN_0`: `status=1` (`1,131` nodes, `2` leaves).

## Results on `data/corpus.json` (`81,482` total arbitrary-deck rules)
1. **All `43 x 42 = 1,806` Non-`R^s` `(U0, U1)` shuffle pairs** (strict 1-to-1 distinctness):
   - Plain `K=27` (unrestricted): **`1,806 NO, 0 SAT, 0 CAP`**
   - Plain `K=37` (prose `no_adj, maxw=12`): **`1,806 NO, 0 SAT, 0 CAP`**
   - `OMIT_PREV K=27` (unrestricted): `1,798 NO, 0 SAT, 8 CAP`
2. **Affine `U0(x) = (a*x + b) % 83`** (`a=2..82, b in {0, 1}` x `16` flagship `B` = `2,592` rules, Plain `K=27` unrestricted):
   - **`2,592 NO, 0 SAT, 0 CAP`** (`5.27s`, `20.35M` nodes)
3. **All `56` untested relative contiguous 26-letter offsets** `TRIG={0}, ORD={off..off+25}` (`off=2..57` x `16` flagship `B` x `82` strides = **`73,472` rules**, prose `no_adj, maxw=12`):
   - **`73,472 NO, 0 SAT, 0 CAP`** (`55.58s`, `121.06M` nodes)
