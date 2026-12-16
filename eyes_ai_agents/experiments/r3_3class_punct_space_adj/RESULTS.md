# 3-Class XGAK ({letters, space, punct}) With Adjacent Punctuation+Space (". " / ", " = U_2 o B) Allowed (N1292)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Fixes the major prose blind spot of `N1249` (where `no_adj = True` forbade punctuation `z = 2` immediately followed by space `z = 1`, i.e., `". "` and `", "`, which account for >95% of English punctuation occurrences).
- **Model & Solver:**
  - Class 0 (`{1..26}` letters, `z = 0`): `P <- P o R^s`.
  - Class 1 (`{0}` space, `z = 1`): `P <- P o B`.
  - Class 2 (`{27..27+mp-1}` punctuation, `z = 2`): `P <- P o U_2`.
  - Transition rules: `z = 2 -> {0, 1}` (**explicitly allows `". "` / `", "` = `U_2 o B`!**), `z = 1 -> {0}`, `z = 0 -> {0, 1, 2}`; budget `<= 1` punct in `privE` (9 chars), `<= 2` punct in `H5 + gapW` (34 chars), `<= 1` punct in `gapE` (8 chars), `max_wlen = 12`.
  - Exact arbitrary-deck (`S_83`) Cluster-1 solver (`solve_3class_adj`, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, `300,000` node cap).
- **Mandatory Planted Calibration:**
  - Planted arbitrary `P_0 in S_83` with `MONGEAN_0` + `REV` (`s = 35`) containing **real adjacent `", "` (`z = 2 -> z = 1`) inside `privE`, `H5`, and `gapE`**: recovered **`status = 1`**.
- **Scope (`16` flagship `B` x `82` strides x `10` `U_2 in {ID, B^-1, B^2, REV, R^{2s}, R^{-s}, FARO_OUT, MONGEAN_0, MILK_FWD, PILES_3_FWD}` = `13,120` rules/regime, `26,240` total):**

| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `3CLASS_ADJ_mp1_K28` (`1` punct slot `{27}`) | 13,120 | 13,079 | 0 | 41 | 221.92s |
| `3CLASS_ADJ_mp4_K31` (`4` punct slots `{27..30}`) | 13,120 | 12,996 | 0 | 124 | 404.05s |
| **Total** | **26,240** | **26,075** | **0** | **165** | **625.97s** |

- **Exact Exclusion Scope:** Excludes all `26,075` solved (`0 SAT`) 3-Class XGAK `{letters, space, punct}` rules with adjacent `". "` / `", "` (`U_2 o B`) allowed across the listed `16 B x 82 s x 10 U_2` grid for `mp in {1, 4}` and arbitrary unknown `P_0 in S_83` (`165 CAP` remain unresolved).
- **Revisit Condition:** Reopen for `165 CAP` rules, `OMIT_PREV` 3-Class XGAK, `>2` punct occurrences in `H5+gapW`, or unknown arbitrary `(U_0, U_1, U_2) in S_83^3`.
