# Petri R3 RETRY-STEP (while P[p] == prev_c: P <- P o U_retry) Sweep (N1261)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Model:** Petri Purho `R3` (`docs/RS02_creator_code_other.md`: `while (d == max) d = ...`) applied as a cipher anti-double mechanism with **ARBITRARY UNKNOWN `P_0 in S_83`**:
  - Before emitting `c_t`: `while P[p_t] == prev_c: P <- P o U_retry` (Mode A: `U_retry = R^s`; Mode B: `U_retry = B`).
  - Then emit `c_t = P[p_t]` and advance `P <- P o (B if p_t == 0 else R^s)`.
  - Guarantees `lag 1 = 0`, preserves all 15 confirmed isomorphs 100% exactly (bijection invariance of `P[p] == prev_c`), and matches `(L1=0, L2=3, L3=3)` on `s in {9..19, 64..74}`.
- **Planted Calibrations (7 real retry fires in W1 & E2, `s=14, MONGEAN_0, K=27`):**
  - `RETRY_Rs`: **recovered `status=1`** (`60,225` nodes, `27` leaves).
  - `RETRY_B`: **recovered `status=1`** (`843,842` nodes, `10,384` leaves).
- **Real-Corpus Results (all `43` catalog `B`, full 4-map strict 1-to-1 distinctness + `W1[63:93)` replay, up to 1 retry in `privW`/`privE`/`gapE` and 2 in `H5+gapW`):**
  - `RETRY_Rs_K27_VIABLE22` (`946` rules, `1M` cap): **`716 NO, 0 SAT, 230 CAP`** (`67.24s`).
  - `RETRY_B_K27_VIABLE22` (`946` rules, `1M` cap): **`632 NO, 0 SAT, 314 CAP`** (`110.02s`).
  - `RETRY_Rs_K27_ALL82` (`3,526` rules, `500k` cap): **`2,624 NO, 0 SAT, 902 CAP`** (`127.84s`).
  - `RETRY_B_K27_ALL82` (`3,526` rules, `500k` cap): **`2,179 NO, 0 SAT, 1,347 CAP`** (`175.99s`).
  - `RETRY_Rs_K37_VIABLE22` (`946` rules, `1M` cap): **`110 NO, 0 SAT, 836 CAP`** (`137.61s`).
  - `RETRY_B_K37_VIABLE22` (`946` rules, `1M` cap): **`96 NO, 0 SAT, 850 CAP`** (`230.60s`).
- **Conclusion:** `6,357 NO, 0 SAT, 4,479 CAP` across `10,836` rule-regimes (`CAP` rules remain unresolved).
