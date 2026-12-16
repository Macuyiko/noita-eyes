# N1248 — Composed `U0 = (B o R^s, R^s o B)` Arbitrary-Deck Sweep & Non-R3 Sparse-Mutation Discriminator

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Part 1 — Composed `U0` Arbitrary-Deck Cluster-1 Sweep:** `16` flagship `B` x `82` strides x `4` compositions `(U0, U1) in {(B o R^s, R^s), (R^s o B, R^s), (B o R^s, B), (R^s o B, B)}` = `5,248` rules at Plain `K=27` (prose `no_adj, maxw=12`, full 4-map + 1-to-1 distinctness, `300k` cap).
- **Part 2 — Non-R3 Sparse-Mutation Generative Discriminator:** Tested `15` value-dependent sparse-mutation deck ciphers (`SWAP(p, 82)+R^s`, `SWAP(p, 55)+R^s`, `SWAP(p, p+41)+R^s`, `Move-To-Back(p)+R^s`, `Pancake-Flip(p)+R^s` across `s in {29, 35, 41}`, `40` prose trials each) against `E1/W1` resync (`[29:33) & [37:50)`), `E4/E5` resync, and corpus lags `[0, 5, 9, 26]`.
- **Note on Cluster-2 Gap-Only Check:** Standalone Cluster-2 `M_late o M_early^-1` (`8` edges) without `E4[68:101) ~ W4[71:104)` / `E4[1:21)` opening join is under-constrained (`3,463/3,526` SAT at `K=27`, `3,520/3,526` SAT `OMIT_PREV K=27`) and is NOT an exclusion.

## Results
- **Part 1 (`COMPOSED_U0_K27`, `5,248` rules):** **`5,248 NO, 0 SAT, 0 CAP`** (`57.18s`, `15.29M` nodes).
- **Part 2 (Sparse-Mutation Discriminator):** All `15` mechanisms fail the `E1/W1` resync gate (`0/40` to `1/40`, vs `40/40` for word-boundary right-action) and distort lag profiles (`SWAP(p, 82)+R^41` lag2=`170.4`; `MTB+R^41` IC=`0.00555`; `SWAP(p, 55)+R^35` lag1=`70.5`).
