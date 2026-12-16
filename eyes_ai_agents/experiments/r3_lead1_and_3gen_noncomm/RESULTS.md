# N1266: LEAD-BY-1 (Pre-Space / Word-Final Trigger) and Non-Commuting 3-Generator Vowel->B2 R3 Sweeps

## 1. Scope & Coordinates
- **Corpus:** Full `1,036`-symbol `data/corpus.json` (`SHA-256 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Solver:** 24-thread Numba arbitrary-deck (`P_0 in S_83`) Cluster-1 solver (`scratch/r3_lead1_and_3gen_noncomm.py`) with full 4-map (`H5 + W1S + H1 + H6`) + strict 1-to-1 slot distinctness + `W1[63:93)` replay.

## 2. Part 1 — LEAD-BY-1 (Word-Final / Pre-Space Trigger)
- **Model:** Dual of `DELAYED-BY-1` (`N1242`). At step `t`, emit `c_t = P_t[p_t]`, then update `P_{t+1} = P_t o B` if `p_{t+1} == 0` (last letter of a word), else `P_{t+1} = P_t o R^s`.
- **Calibration:** Planted arbitrary-`P_0` `R35 + MONGEAN_0` `K=27` recovered `status=1` in `525` nodes.
- **Scope:** All `43` catalog `B` × `82` strides = `3,526` rules per regime (`max_wlen=12`, `no_adj`, `500k` node cap):
  - `LEAD1_PLAIN_K27` (`3,526` rules): **`3,526 NO, 0 SAT, 0 CAP`** (`6.61s`)
  - `LEAD1_PLAIN_K37` (`3,526` rules): **`3,525 NO, 0 SAT, 1 CAP`** (`5.14s`)
  - `LEAD1_OMIT_K27` (`3,526` rules): **`3,525 NO, 0 SAT, 1 CAP`** (`5.39s`)
- **Total Part 1:** `10,578` rules -> **`10,576 NO, 0 SAT, 2 CAP`** (`17.14s`).

## 3. Part 2 — Non-Commuting 3-Generator Vowel/Consonant/Space R3 (`3GEN_NC`)
- **Model:** Space (`p=0`) -> `B_1`, English vowels (`{1,5,9,15,21}`) -> non-cyclic `B_2 in {REV, B_1^-1, FARO_OUT, MONGEAN_0}`, consonants -> `R^s` (`K=27`, bracketed `E1/W1` spaces `z[29]=z[32]=z[37]=space`, `max_wlen=12`, `300k` node cap).
- **Calibration:** Planted arbitrary-`P_0` `V->REV, SP->MONGEAN_0, C->R35` recovered `status=1` (`3,181` nodes, `3` leaves, `22.34s`).
- **Scope:** `16` flagship `B_1` × `82` strides = `1,312` rules per `B_2` (`5,248` rules total):
  - `V_REV`: **`1,291 NO, 0 SAT, 21 CAP`** (`45.92s`)
  - `V_B1_INV`: **`1,130 NO, 0 SAT, 182 CAP`** (`44.64s`)
  - `V_FARO_OUT`: **`974 NO, 0 SAT, 338 CAP`** (`50.38s`)
  - `V_MONGEAN0`: **`774 NO, 0 SAT, 538 CAP`** (`53.92s`)
- **Total Part 2:** `5,248` rules -> **`4,169 NO, 0 SAT, 1,079 CAP`** (`194.86s`).
