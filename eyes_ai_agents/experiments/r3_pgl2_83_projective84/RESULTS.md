# Projective Line P^1(F_83) (M = 84) PGL(2, 83) Mobius Right-Action R3 Sweep (N1284)

- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Motivation:** Explicitly left open by `N793` ("explicit 84-point infinity counterexample retained") and not covered by `N1278` (`M = 84..128` card shuffles). Tests modular-group / projective linear fractional right-action `PGL(2, 83)` acting on the `M = 84`-point projective line `P^1(F_83) = {0..82, inf=83}` with arbitrary unknown `P_0 in S_84`.
- **Model & Solver:**
  - `U0 = T_s` (`x -> (x + s) mod 83`, `inf -> inf` for `s = 1..82`), plus full-84 cyclic shift `R84^s` (`x -> (x + s) mod 84` moving `inf`, `s = 1..83`).
  - `U1 = B(x) = (a*x + b) / (c*x + d) mod 83` on `P^1(F_83)` (`-d/c -> inf`, `inf -> a/c`):
    1. All `6,806` pure inversions `k / (x + d)` (`k in 1..82`, `d in 0..82`, including `1/x` and `-1/x`).
    2. `650` trace-0 involutions `(a*x + b) / (x - a)` (`a in 1..82`, `b in {0,1,2,3,41,80,81,82}`, `det != 0`).
  - Exact 128-bit (`2 x uint64`) arbitrary-deck (`S_84`) Cluster-1 solver (`solve_M_rule`, full 4-map `H5+W1S+H1+H6` + strict 1-to-1 slot distinctness + `W1[63:93)` replay, `maxw = 12`, `300,000` node cap).
- **Mandatory Planted Calibration:**
  - Planted arbitrary `P_0 in S_84` with `T_35` and `S: x -> -1/x` (`K = 27`): recovered `status = 1`, `1,930` nodes, `1` leaf (`7.47s`).
- **Results (`849,552` rules total, `213.6s` on 24 threads):**

| Regime | Rules | NO | SAT | CAP | Time |
|---|---:|---:|---:|---:|---:|
| `PGL2_INV_d01_PL27` (`d in {0,1,82}`, all `82 T_s`, Plain `K=27`) | 20,172 | 20,172 | 0 | 0 | 15.02s |
| `PGL2_INV_d01_PL37` (`d in {0,1,82}`, all `82 T_s`, Plain `K=37`) | 20,172 | 20,172 | 0 | 0 | 20.34s |
| `PGL2_INV_d01_OM27` (`d in {0,1,82}`, all `82 T_s`, `OMIT_PREV K=27`) | 20,172 | 20,172 | 0 | 0 | 12.87s |
| `PGL2_ALL6806_PL27` (all `6,806 k/(x+d)` x `82 T_s`, Plain `K=27`) | 558,092 | 558,092 | 0 | 0 | 52.07s |
| `PGL2_ALL6806_OM27_V22` (all `6,806 k/(x+d)` x `22` viable `T_s`, `OMIT_PREV K=27`) | 149,732 | 149,732 | 0 | 0 | 91.37s |
| `PGL2_R84_INV_d0_PL27` (`82 k/x` x `83 R84^s`, Plain `K=27`) | 6,806 | 6,806 | 0 | 0 | 1.00s |
| `PGL2_R84_INV_d0_OM27` (`82 k/x` x `83 R84^s`, `OMIT_PREV K=27`) | 6,806 | 6,806 | 0 | 0 | 4.42s |
| `PGL2_TR0_INV_PL27` (`650` trace-0 involutions x `82 T_s`, Plain `K=27`) | 53,300 | 53,300 | 0 | 0 | 7.57s |
| `PGL2_TR0_INV_OM27_V22` (`650` trace-0 involutions x `22` viable `T_s`, `OMIT_PREV K=27`) | 14,300 | 14,300 | 0 | 0 | 8.99s |
| **Total** | **849,552** | **849,552** | **0** | **0** | **213.6s** |

- **Exact Exclusion Scope:** All `849,552` listed `P^1(F_83)` (`M = 84`) Mobius right-action R3 rules with arbitrary unknown `P_0 in S_84` are strictly refuted (`0 SAT, 0 CAP`) under Cluster-1 alignments and prose spacing (`maxw = 12`).
- **Revisit Condition:** Reopen only for non-listed general `PGL(2, 83)` elements `(a*x+b)/(x+d)` with `a != 0, -d`, `K > 37`, blank-skipping `inf` emissions, or unknown arbitrary `B in S_84`.
