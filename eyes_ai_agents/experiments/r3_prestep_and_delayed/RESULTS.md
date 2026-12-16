# N1242 — `PRE-STEP R3` (Update-Before-Read) & `DELAYED-BY-1` Space-Trigger Arbitrary-Deck Sweeps

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Engine:** 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`openD`, `remW/remE`, `FastH5+E1`, full 4-map `H5+W1S+H1+H6` with 1-to-1 slot distinctness; prose spacing `no_adj=True, max_wlen=12`, `300k` node cap).
- **Models (both 100% preserving all observed isomorphs and exact `E1/W1`, `E4/E5` resyncs, previously untested):**
  1. **`PRE-STEP R3`:** `P <- P o (U1 if p == 0 else R^s); c <- P[p]`. Equivalent in post-step coordinates to `ORD_equiv = {(1+s)%83 .. (K-1+s)%83}` and `TRIG_equiv = {U1[0]}`. Tested for `U1 = B` (`K=27, K=37`), `U1 = R^s o B` (`K=27`), and `U1 = B o R^s` (`K=27`).
  2. **`DELAYED-BY-1 R3`:** `c <- P[p]; P <- P o (B if prev_p == 0 else R^s)` (`B` fires one step after space, i.e., on the first letter of the next word; tested both initial `prev_z_24 in {0, 1}`, plus `W1[63:93)` replay).

## Planted Calibrations (100% Recovery)
- `PRE-STEP R3 K=27 R17 + MONGEAN_0 (B[0]=81)`: `status=1` (`221` nodes, `1` leaf).
- `DELAYED-BY-1 R3 K=27 R17 + MONGEAN_0`: `status=1` (`3,523` nodes, `27` leaves).

## Results on `data/corpus.json` (`43 B x 82 s = 3,526` rules per sweep, `21,156` total)
- `PRESTEP_K27`: **`3,526 NO, 0 SAT, 0 CAP`** (`2.79s`, `6.74M` nodes)
- `PRESTEP_K37`: **`3,526 NO, 0 SAT, 0 CAP`** (`6.69s`, `27.08M` nodes)
- `PRESTEP_RsB_K27`: **`3,526 NO, 0 SAT, 0 CAP`** (`2.77s`, `6.52M` nodes)
- `PRESTEP_BRs_K27`: **`3,526 NO, 0 SAT, 0 CAP`** (`2.81s`, `6.44M` nodes)
- `DELAYED1_K27`: **`3,526 NO, 0 SAT, 0 CAP`** (`16.64s`, `8.61M` nodes)
- `DELAYED1_K37`: `3,525 NO, 0 SAT, 1 CAP` (`11.47s`, `43.29M` nodes)
