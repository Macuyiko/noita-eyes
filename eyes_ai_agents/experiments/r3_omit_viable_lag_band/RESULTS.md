# OMIT_PREV Viable Short-Lag Band (s in {9..19, 64..74}) Wide K=42..45 & Full K=82 All-Scattered-S Sweep (N1255)

- **Corpus:** `data/corpus.json` (full 1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Deduplicated lag-profile forensics (`N1254`) established that `OMIT_PREV` R3 matches the corpus's `(L1=0, L2=3, L3=3, L4=11)` profile only in the band `s in {9..19, 64..74}` (22 strides).
- **Models & Scope (ARBITRARY UNKNOWN `P_0 in S_83`, all `43` catalog `B` x `22` viable strides = `946` rules/run):**
  1. **Unbracketed Wide `OMIT_PREV` (`K=42, K=45`, `3M` node cap, prose `no_adj maxw=12`):**
     - Calibration (`K=45, s=14, MONGEAN_0`): **recovered `status=1`** (`338,055` nodes, `81,640` leaves).
     - `K=42`: `945 NO, 1 loose SAT ('REV_BOTH_HALF', 10), 0 CAP` (`75.58s`).
     - `K=45`: `945 NO, 1 loose SAT ('REV_BOTH_HALF', 10), 0 CAP` (`153.97s`).
     - **Strict Verification of `('REV_BOTH_HALF', 10)`** (full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` `OMIT_PREV` replay, `5M` cap): **`0` strict hits across ALL `K in {37, 40, 41, 42, 43, 45}`** (`K=42`: `34,368` leaves -> `0` strict; `K=45`: `59,107` leaves -> `0` strict in `0.55s`). Thus **effective strict result: `946/946 NO, 0 SAT, 0 CAP`** for both `K=42` and `K=45`!
  2. **Bracketed Full `OMIT_PREV K=82` & All `C(82,26)` Arbitrary Scattered-`S` (`z[29]=z[32]=z[37]=1`, `maxw=10`, full 4-map + strict 1-to-1 distinctness + `W1[63:93)` replay, `5M` cap):**
     - Calibration (`K=82, s=14, MONGEAN_0`): **recovered `status=1`** (`72,198` nodes, `24,705` leaves, `9.07s`).
     - Real corpus: **`946 NO, 0 SAT, 0 CAP`** (`1,394.05s`).
- **Conclusion:** Exact `0`-CAP exclusion of Wide `OMIT_PREV K=42, 45` (unbracketed, strictly verified) AND Full `OMIT_PREV K=82` / All `C(82,26)` Arbitrary Scattered-`S` (bracketed) across all `43` catalog `B` on the entire viable short-lag stride band `{9..19, 64..74}`.
