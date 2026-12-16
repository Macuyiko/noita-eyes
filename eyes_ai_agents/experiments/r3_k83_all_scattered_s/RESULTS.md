# R3 Full K=83 & All C(82,26) Arbitrary Scattered-S Bracketed Sweep (N1252)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** Plain R3 (`c_t = P_t[p_t]`, `P_{t+1} = P_t o U_1` on `p_t = 0`, `P_{t+1} = P_t o R^s` on `p_t in {1..82}`) with **ARBITRARY UNKNOWN `P_0 in S_83`** and **NO alphabet-size restriction (`K = 83`)**. Because `ORD = {1..82}` contains every non-zero slot, a proof of `NO` simultaneously excludes:
  1. Full 83-symbol plaintext encodings (BPE-83, digraph-83, full 83-char printable ASCII, deterministic homophonic-83), AND
  2. **All `C(82, 26) ~ 1.46e21` arbitrary scattered plaintext slot subsets `S`** (every inner S-box `T in S_83` fixing `0` and every `83`-cycle `U_0` conjugated to `R^s`!).
- **Scope & Bracketing:** All `43` catalog `B` permutations x `82` strides `s in 1..82` = **`3,526` rules**, enforcing full Cluster-1 4-map (`H5 + W1S + H1 + H6`) strict 1-to-1 slot distinctness + `W1[63:93)` z-pin replay, under word-boundary bracketing of the two 4-letter differing words in `E1/W1` (`z[29] = z[32] = z[37] = 1`, `max_word_len = 10`, no adjacent spaces).
- **Planted Calibration:** Random arbitrary-deck `P_0 in S_83`, `R^35 + MONGEAN_0`, full `K=83` alphabet with `z[29]=z[32]=z[37]=1` -> **recovered `status=1`** (`76,496` nodes, `19,454` leaves, `16.05s`).
- **Real-Corpus Result:** **`3,526 NO, 0 SAT, 0 CAP`** (`1,527,336,223` DFS nodes, `514,059,226` leaves, `466.14s`).
- **Conclusion:** Exact exclusion of Full `K=83` Plain R3 AND all `C(82,26)` arbitrary scattered-`S` / arbitrary inner-S-box Plain R3 across all `43` catalog `B` x `82` strides under bracketed `E1/W1` word boundaries (`z[29]=z[32]=z[37]=1`, `max_wlen=10`).
