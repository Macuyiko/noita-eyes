# N1502 — Petri R3 Reject-and-Step-Again Anti-Repeat XGAK (`if c == prev_c: P <- P o U_col; c = P[p]`, All 43 Catalog B × All 82 Strides = 7,052 Rules)

## Summary
Directly tested Petri Purho's `RS02_creator_code_other.md R3` reject-and-step-again anti-repeat idiom (`while (c == prev_c) step again`) on `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed):
- **Variant A (`EXTRA_RS`):** `c = P[p]; if c == prev_c: P = P o R^s; c = P[p]; prev_c = c; P = P o (B if p == 0 else R^s)`.
- **Variant B (`EXTRA_B`):** `c = P[p]; if c == prev_c: P = P o B; c = P[p]; prev_c = c; P = P o (B if p == 0 else R^s)`.
- Automatically guarantees `lag = 1 = 0/1,018` for all `82` strides `s in 1..82`, preserves all `34` bijective isomorphs (`P_0` cancels completely), and preserves `E1/W1` & `E4/E5` re-syncs.
- Solved with exact collision feasibility pruning (`can_sp_col`, `can_las_col`, `can_lal_col`), single-bit pins for space/post-space collisions, exact rigid collision bijection `L_d = f_d o U_col o f_d^{-1}`, fast `W1S` pre-filtering, and total-collision iterative deepening (`lim_col = 0..3`, `Plain K = 27`, arbitrary `P_0 in S_83`, `no_adj = True`, `max_wlen = 12`, `cap = 150,000`).

## Mandatory Planted Calibrations (Arbitrary `P_0`, With Real Collisions)
- `EXTRA_RS` (`s = 14, MONGEAN_0, cols W1 = 4, E2 = 4`): **`status = 1`** (`78.87s` incl. JIT).
- `EXTRA_B` (`s = 14, FARO_OUT, cols W1 = 4, E2 = 4`): **`status = 1`** (`0.04s`).

## Results
| Slice | Scope (`Plain K=27`, Arbitrary `P_0`, `max_col=3`) | Rules | `NO` (Exact) | `SAT` | `CAP` (`150k`) | Runtime |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| `R3_REJECT_EXTRA_RS_ALL82` | `43 catalog B × ALL 82 strides (1..82)` | `3,526` | **`2,239` (`63.50%`)** | **`0`** | `1,287` | `153.00s` |
| `R3_REJECT_EXTRA_B_ALL82` | `43 catalog B × ALL 82 strides (1..82)` | `3,526` | **`1,738` (`49.29%`)** | **`0`** | `1,788` | `94.58s` |
| **Total (`N1502`)** | **Both Petri `R3` Reject-and-Step-Again variants** | **`7,052`** | **`3,977` (`56.40%`)** | **`0`** | **`3,075`** | **`247.58s`** |

## Exact Scope & Conclusion
- Across `7,052` completely untested arbitrary-`P_0` Petri `R3` Reject-and-Step-Again rules (`max_col = 3` total in `privW + privE + H5 + gapW`), **`3,977` (`56.40%`) are strictly refuted (`NO`)** and **`0` return `SAT`**.
- The `3,075` `CAP` rules (`status = 2` at `150k` nodes, concentrated at small `|s|` where `col_pt` is wide) remain `UNKNOWN`, not excluded.
- Script: `scratch/r3_reject_step_again.py`.
