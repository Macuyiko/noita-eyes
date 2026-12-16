# N1247 — Full `OMIT_PREV K=37` Closure & `63` Scattered Inner S-Box `T` Layouts

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`openD`, `remW/remE`, `FastH5+E1`, full 4-map `H5+W1S+H1+H6` with strict 1-to-1 slot distinctness, prose spacing `no_adj=True, max_wlen=12`).

## Results on `data/corpus.json`
1. **Full `OMIT_PREV K=37`** across all `43 B x 82 s = 3,526` rules (`500k` node cap, closing the `27` previously untested `B` shuffles beyond `N1216`'s `16`-`B` set):
   - **`3,515 NO, 0 SAT, 11 CAP`** (`156.52s`, `275.23M` nodes)
2. **Non-contiguous / scattered inner S-box `T`** (`c_t = P_t[T[p_t]]`, `ORD = T({1..26})`, `TRIG = {T[0]}`): `63` unique scattered layouts (quadratic residues `p^2 mod 83`, cubes `p^3 mod 83`, inverses `p^-1 mod 83`, primitive-root exponentials `g^p mod 83`, all `43` named shuffles as inner S-box `T`, plus `15` Python MT19937 integer/Noita-keyword shuffled `T`) x `16` flagship `B` x `82` strides = **`82,656` rules** (`300k` cap; planted `T_PY_noita + R17 + MONGEAN_0` recovered in `106` nodes):
   - **`82,652 NO, 0 SAT, 4 CAP`** (`112.83s`, `231.29M` nodes)
