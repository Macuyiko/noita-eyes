# N1239 — R3 + Word-Length-Dependent Space Shuffle B(wlen) Without wpos Reset (Cluster-1 Arbitrary Deck)

- **Date:** 2026-11-27
- **Corpus:** `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, full 1,036 symbols; zero-based, header-inclusive, half-open intervals).
- **Prior exposure:** All 1,036 corpus symbols previously exposed.

## Model & Calibration
Tests standard right-action R3 where non-space letters accumulate `P <- P o R^s` (NO undo of `R^{s*wlen}` on space, distinct from Model-7 `N1236`), while spaces apply a word-length-dependent permutation `P <- P o B(wlen)` and reset `wlen <- 0`:
- `36` non-commuting `B(wlen)` tables: `B0 o R^L` and `R^L o B0` (for 12 flagship `B0`), `PILES(L+2)` fwd/rev, `REV_PREF(min(83, (L+1)*c))` (`c=2..7`), `CUT_REV(L+1)`, and iterated powers `FARO_OUT^{L+1}`, `MONGEAN_0^{L+1}`, `MILK_FWD^{L+1}`.
- Grid: `36` tables x `82` strides = `2,952` rules per `K` at `K=27` and `K=37` (arbitrary `P0 in S_83`, Cluster-1 `FastH5 + E1` + joint `H5+W1S` 1-to-1 slot distinctness + `W1[63:93)` replay, prose spacing `no_adj=True, max_wlen=12`, `z=1`-first branching).
- **Calibration:** Planted arbitrary-deck witness (`K=27, s=17, PILES_L+2_FWD`) recovered `status=1` in `241` nodes.

## Results on `data/corpus.json`
- `R3_BWLEN K=27` (`2,952` rules): `NO=2,952, SAT=0, CAP=0` (`17.6s`).
- `R3_BWLEN K=37` (`2,952` rules): `NO=2,952, SAT=0, CAP=0` (`0.95s`).

## Revisit Condition
Scoped to Cluster-1 alignments, prose spacing (`no_adj, max_wlen=12`), `K <= 37`, and the 36 listed `B(wlen)` families. Other `B(wlen)` functions, `OMIT_PREV` with `B(wlen)`, or wider `K` remain open.
