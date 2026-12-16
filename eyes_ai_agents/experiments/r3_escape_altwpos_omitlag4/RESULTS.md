# N1241 — `ESCAPE_SLOT`, Alternating `wpos % 2`, and Deep Lag-4 `OMIT_PREV` Arbitrary-Deck Sweeps

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`H5 + W1S + H1 + H6` with 1-to-1 slot distinctness and `W1[63:93)` replay; prose spacing `no_adj=True, max_wlen=12`).
- **Motivation:** Corpus lag forensics revealed `lag 1 = 0/1018 (0.00x)`, `lag 2 = 5/1009 (0.41x)`, `lag 3 = 9/1000 (0.75x)`, and a `2.18x` spike at `lag 4 = 26/991` (`19` deduplicated unique hits, `p ~ 0.002`), plus cross-panel collisions inside synchronized blocks solely at lag 2 (`W1[34]==E1[36]`, `E4[22]==E5[24]`) and lag 4 (`E1[21]==W1[25]`, `E5[32]==E4[36]`). Monte Carlo confirmed `OMIT_PREV` at `s in {21, 22}` (`4*21 ≡ +1 mod 83`) and alternating `wpos % 2` steps `(s1, s2)` with `s1+s2 ≡ 41, 42 (mod 83)` reproduce `[0, 5, 9, 26]`.

## Planted Calibrations (100% Recovery)
1. `ESCAPE_SLOT` (`K=27, esc=27, s=21 + MONGEAN_0`, 3 space-escape fires): `status=1` (`49,648` nodes, `14,940` leaves).
2. `ALT_WPOS` (`K=27, (R29, R12) + MONGEAN_0`, lag-4 band): `status=1` (`67` nodes, `2` leaves).
3. `OMIT_PREV` wide solver calibrated in `N1238` (`K=45, K=52` 100% recovered).

## Results on `data/corpus.json`
1. **`ESCAPE_SLOT` R3** (`if P[p] == prev_c: emit P[esc]`, `43 B x 82 s = 3,526` rules/run, `300k` cap):
   - `K=27, esc=27`: `3,519 NO, 0 SAT, 7 CAP` (`20.62s`, `18.89M` nodes)
   - `K=27, esc=82`: `3,525 NO, 0 SAT, 1 CAP` (`2.22s`, `15.19M` nodes)
   - `K=37, esc=37`: `3,511 NO, 0 SAT, 15 CAP` (`29.20s`, `152.99M` nodes)
2. **Alternating `wpos % 2` step `(R^{s1}, R^{s2}) + B` on space** (`399` structured `(s1, s2)` pairs including all `s1+s2 ≡ 41, 42, 0`, `s2=s1+1`, `s2=2s1` x `16` flagship `B` = `6,384` rules/K, both initial parities `0, 1`, `300k` cap):
   - `K=27`: **`6,384 NO, 0 SAT, 0 CAP`** (`19.03s`, `14.99M` nodes)
   - `K=37`: `6,383 NO, 0 SAT, 1 CAP` (`10.92s`, `52.25M` nodes)
3. **Deep `OMIT_PREV` on the `lag-4` band `s in {20, 21, 22, 61, 62, 63}` x `43 B = 258` rules** (`3,000,000` node cap):
   - `K=37`: **`258 NO, 0 SAT, 0 CAP`** (`39.60s`, `13.22M` nodes)
   - `K=42`: **`258 NO, 0 SAT, 0 CAP`** (`12.48s`, `55.17M` nodes)
   - `K=45`: **`258 NO, 0 SAT, 0 CAP`** (`28.67s`, `118.72M` nodes)
