# Cluster-1-Free Independent Cluster-2 (W4/E5 + W4[67] 1-Char Insertion) Exact R3 Sweep (N1293)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Independently verifies Cluster-1 sweeps (`N1235`–`N1292`) using **zero** Cluster-1 (`E1`/`W1`/`E2`) equations, coordinates, or assumptions, superseding misaligned `N1237` Part 2 coordinates with exact verified Cluster-2 spans from `data/corpus.json`.
- **Exact Cluster-2 Formulation (Arbitrary Unknown `P_0 in S_83`):**
  1. `W4[1:21) == E5[1:21)` and `W4[22] == E5[22]` -> `P_{23}^{W4} == P_{23}^{E5}` (anchor `P_23 = I`).
  2. Divergent spans `W4[23:34)` (`11` chars) vs `E5[23:33)` (`10` chars) re-synchronize via `M_mid`: `W4[34:67) ~ E5[33:66)` (`delta = -1`, `33` chars, `6` confirmations, `27` edges).
  3. `W4[67]` is a 1-char insertion (`U_ins in {R^s, B}`), immediately producing `M_late`: `W4[68:101) ~ E5[66:99)` (`delta = -2`, `33` chars, `5` confirmations, `28` edges), where `M_mid^{-1} o M_late = f_{E5,66} o U_ins o f_{E5,66}^{-1}` (`9` directly observed arrows, `0` fixed points, `0` 2-cycles).
  4. Joint 2-map (`M_mid + M_late`) graph (`55` edges across `46` symbols) + strict 1-to-1 slot distinctness (`500,000` node cap, prose `no_adj`, `maxw = 12`).
- **Mandatory Planted Calibration:**
  - Planted arbitrary `P_0 in S_83` with `MONGEAN_0` + `s = 35` (`K = 27`, 1-char insertion `'s'` at `W4[67]`): recovered **`status = 1`** in `196,043` nodes (`13.16s`).
- **Results (`7,998` rules across all `43` catalog `B`, `3.81B` nodes, `1,589.3s` on 24 threads):**

| Regime | Rules | NO | SAT | CAP | Nodes | Time |
|---|---:|---:|---:|---:|---:|---:|
| `C2_W4E5_PLAIN_K27_ALL82` (`all 82 s`) | 3,526 | 440 | 0 | 3,086 | 1,590,814,709 | 581.42s |
| `C2_W4E5_PLAIN_K37_ALL82` (`all 82 s`) | 3,526 | 41 | 0 | 3,485 | 1,751,284,447 | 748.09s |
| `C2_W4E5_OMIT_K27_V22` (`22 viable s`) | 946 | 36 | 0 | 910 | 465,551,490 | 259.82s |
| **Total** | **7,998** | **517** | **0** | **7,481** | **3,807,650,646** | **1,589.33s** |

- **Exact Scope & Interpretation:** Because `divE (10)` x `divW (11)` generates up to `144 x 233 = 33,552` pairs before `M_mid` pruning (without `E4[68:102)~W4[71:105)` or `E4[1:21)` pruning), `7,481/7,998` rules hit the `500k` cap and remain `UNRESOLVED`; `517` rules are independently refuted with **zero** Cluster-1 equations and `0 SAT` found anywhere.
- **Revisit Condition:** Reopen by adding `E4` (`E4[68:102)~W4[71:105)` + `E4[68:98)~E5[69:99)` + `E4[24:45)` literal re-syncs) to prune the `33k` `(divE, divW)` pairs down to `<100`.
