# 14 Sparse 2-Symbol Trigger 2-Class XGAK Sets Across All 43 Catalog B (49,364 Rules) (N1298)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Explicitly left open by `N1295` and directly aligned with sparse 2-Class XGAK (`P_{t+1} = P_t o B` for `p in T = {a, b}`, else `R^s`). Sparse 2-symbol classes (`~12–28%` frequency) preserve literal re-sync bursts far better than 50/50 letter splits while allowing adjacent triggers (`' e'`, `'ee'`, `'te'`, `'th'`, `max_r1 = 2`) and unlimited trigger-free gaps.
- **Solver:** Exact 24-thread Numba arbitrary-deck (`S_83`) Cluster-1 solver (`run_mt_batch`, space-boundary-pinned `d = 0, 3, 8 => slot 0`, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, `max_r1 = 2`, `300,000` node cap).
- **Mandatory Planted Calibrations:**
  - `SP_E {0, 5}` (`sp_in_T = True`): recovered **`status = 1`**.
  - `E_T {5, 20}` (`sp_in_T = False`): recovered **`status = 1`**.
- **Results (`14` classes x `43` catalog `B` x `82` strides = `49,364` rules, `404.38s` on 24 threads):**
  - `SP_E`, `SP_T`, `SP_A`, `SP_O`, `SP_I`, `SP_N`, `SP_S`, `E_T`, `A_E`, `E_O`, `E_I`, `A_O`, `T_H`: all `13` classes **`3,526 / 3,526 NO, 0 SAT, 0 CAP`**!
  - `S_T {19, 20}`: **`3,523 NO, 0 SAT, 3 CAP`** (`34.45s`).
  - **Total: `49,361 NO`, `0 SAT`, `3 CAP` across `49,364` rules (`404.38s`).**
- **Exact Exclusion Scope:** Excludes all `49,361` solved (`0 SAT`) 2-symbol trigger rules across the `14` listed sparse pairs and all `43` catalog `B` with arbitrary unknown `P_0 in S_83`, `K = 27`, space-pinned `E1/W1` diff boundaries, and `max_r1 = 2` (`3 CAP` remain unresolved).
- **Revisit Condition:** Reopen for `3 CAP` rules, `OMIT_PREV` multi-symbol triggers, other `C(27,2)` pairs, or unknown arbitrary `B in S_83`.
