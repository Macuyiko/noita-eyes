# N1249 — 2-Trigger Punctuation R3 (`10,496` Rules) & Non-Cyclic Alternating `wpos % 2` (`17,630` Rules)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver with full 4-map (`H5+W1S+H1+H6`) strict 1-to-1 slot distinctness, `W1[63:93)` replay, prose spacing (`no_adj, max_wlen=12`), `300k` node cap.

## Planted Calibrations (100% Recovery)
1. `2TRIG_PUNCT K=28 R17 + MONGEAN_0 + ID` (1 period in `privE` and 1 period in `H5`): `status=1` (`7,791` nodes, `35` leaves).
2. `NONCYC_ALT_WPOS K=27 (even=R17, odd=MONGEAN_0, space=REV)`: `status=1` (`95` nodes).

## Results on `data/corpus.json` (`28,126` arbitrary-deck rules)
1. **2-Trigger Punctuation R3 (`K=28`, `0`=space->`B`, `27`=punct->`U2`, `1..26`=letters->`R^s`, `<=1` punct in `privE`, `H5+gapW`, `gapE`, `16` flagship `B` x `82` strides = `1,312`/mode):**
   - `U2 = ID` (no-op on punct): `1,310 NO, 0 SAT, 2 CAP` (`30.76s`)
   - `U2 = B^-1`: `1,311 NO, 0 SAT, 1 CAP` (`5.84s`)
   - `U2 = B^2`: `1,311 NO, 0 SAT, 1 CAP` (`7.32s`)
   - `U2 = REV`: **`1,312 NO, 0 SAT, 0 CAP`** (`6.04s`)
   - `U2 = R^{2s}`: `1,310 NO, 0 SAT, 2 CAP` (`6.45s`)
   - `U2 = R^{-s}`: `1,309 NO, 0 SAT, 3 CAP` (`6.27s`)
   - `U2 = FARO_OUT`: `1,311 NO, 0 SAT, 1 CAP` (`7.25s`)
   - `U2 = MONGEAN_0`: **`1,312 NO, 0 SAT, 0 CAP`** (`6.86s`)
   - **Total:** `10,486 NO, 0 SAT, 10 CAP`.
2. **Non-Cyclic Alternating `wpos % 2`** (`even wpos -> R^s`, `odd wpos -> B`, `space -> U_sp in {B, R^s, REV, B^-1, B^2}`, `43 B x 82 s x 5 = 17,630` rules, `K=27`, both initial `wpos_25` parities `0, 1`):
   - **`17,629 NO, 0 SAT, 1 CAP`** (`12.73s`, `69.01M` nodes).
