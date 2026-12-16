# All 1,806 Non-R^s (U0, U1) Shuffle Pairs Under VOWELS_5 Trigger (N1288)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** `N1243` tested all `43 x 42 = 1,806` ordered distinct non-$R^s$ card-shuffle pairs `(U0, U1)` only under emitted space trigger `TRIG = {0}`, while `N1267` tested multi-symbol triggers (`VOWELS_5`, parity, etc.) only with `U0 = R^s`. This experiment closes the intersection: non-$R^s$ `(U0, U1)` 2-class XGAK with vowel trigger `T = VOWELS_5 = {a, e, i, o, u}` (`K = 27`, space-pinned `E1/W1` diff boundaries `d = 0, 3, 8 => slot 0`, `max_r1 = 3`, arbitrary unknown `P_0 in S_83`, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, `300,000` node cap; solver `run_mt_batch` calibrated `100%` in `N1267`).
- **Results (`98.24s` on 24 threads):**
  - `NONRS_VOWELS_5` (`1,806` ordered `(B1, B2)` pairs): **`1,806 NO`, `0 SAT`, `0 CAP`**.
  - (Note: the follow-up `NONRS_SILENT_S3_K26` / `S1_K26` batch in the same script was cancelled before completion because low-order involution `U0` pairs saturated the `300k` cap; it is NOT excluded here.)
- **Exact Exclusion Scope:** Excludes all `1,806` ordered distinct `(B1, B2)` pairs from the `43`-shuffle catalog under `VOWELS_5` (`{1, 5, 9, 15, 21}`) 2-class XGAK with `K = 27`, space-pinned `E1/W1` diff boundaries, and arbitrary unknown `P_0 in S_83`.
- **Revisit Condition:** Reopen for non-$R^s$ Silent Space `K = 26`, other non-$R^s$ multi-symbol trigger classes, or unknown arbitrary `(U0, U1) in S_83 x S_83`.
