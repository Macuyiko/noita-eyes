# OMIT_PREV Word-Length B(wlen) and wpos Rising-Hazard R^{f(w)} Sweep (N1262)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** `OMIT_PREV` counterpart of `N1254` (Petri `D9` word-length-keyed `B(wlen)` on space & Petri `R1` within-word rising-hazard `R^{f(w)}` on letters) with **ARBITRARY UNKNOWN `P_0 in S_83`**, looping over all `w0 in 0..7` at pos 25, enforcing full 4-map `H5+W1S+H1+H6` strict 1-to-1 slot distinctness + `W1[63:93)` `OMIT_PREV` replay (`K=27`, `max_wlen=18`, `500k` cap).
- **Planted Calibrations:**
  - `OMIT_BWLEN` (`PILES(w+1), s=14, K=27`): **recovered `status=1`** (`2,275` nodes, `5` leaves).
  - `OMIT_HAZARD` (`f(w) = (w+14)%83, MONGEAN_0, K=27`): **recovered `status=1`** (`526` nodes, `3` leaves).
- **Real-Corpus Results (`21,684` rules, `183.9s`):**
  - `OMIT_BWLEN_K27_ALL82` (`102` families x `82` strides = `8,364` rules): **`8,334 NO, 0 SAT, 30 CAP`** (`74.30s`).
  - `OMIT_HAZ_LIN+1_43B` (`3,569` rules): **`3,565 NO, 0 SAT, 4 CAP`** (`34.60s`).
  - `OMIT_HAZ_LIN-1_43B` (`3,569` rules): **`3,567 NO, 0 SAT, 2 CAP`** (`28.76s`).
  - `OMIT_HAZ_EXP2_43B` (`3,526` rules): **`3,526 NO, 0 SAT, 0 CAP`** (`25.68s`).
  - `OMIT_HAZ_QUAD_16B` (`2,656` rules): **`2,656 NO, 0 SAT, 0 CAP`** (`20.57s`).
- **Conclusion:** **`21,648 NO, 0 SAT, 36 CAP`** across all `21,684` `OMIT_PREV` `B(wlen)` and `R^{f(w)}` rules.
