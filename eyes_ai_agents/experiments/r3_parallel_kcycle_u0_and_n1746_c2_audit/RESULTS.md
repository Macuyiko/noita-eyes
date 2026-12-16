# First-Ever Parallel Short-Cycle / Multi-Layer Wheel `U_0` (`k=2..41` Across `3,577` `B`s) + Coupled Cluster-1+2 (`H5+W1S+H1+H6+H3+M_late`, `1.5M`) Audit of `N1746` `CAT43` `RQ`/`Swap`/`MTB` (`N1749`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Part 1 — Parallel Short-Cycle / Multi-Layer Wheel $U_0 \in S_{83}$ (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$, Cluster-1 exact 4-map solver, `cap=150k`):**
  - `230` unique verified exact zero-repeat parallel-`k`-cycle permutations across orders $k \in \{2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 16, 20, 27, 41\}$ (e.g., `27` disjoint `3`-cycles `(p, p+27, p+54)` + remainder action, `20` disjoint `4`-cycles + `3`-cycle, `16` disjoint `5`-cycles + `3`-cycle, etc. — naturally producing `lag1=0`, suppressed `lag2`, elevated `lag3`, and all 13 constant-bijection isomorphs).
  - Swept across ALL `43` `CAT43` (Plain + `PRE-STEP`), ALL `237` `NONCAT237` (Plain), and `20` core multi-order representatives across ALL `3,297` `PRNG10` `B`s (`140,230` rules total).
- **Part 2 — Zero-Stutter, Zero-Header Coupled Cluster-1 (`H5+W1S+H1+H6`) + Coupled Cluster-2 (`H3: E4[68:102)~W4[71:105)` 34 cells + `M_late: E4[68:98)~E5[69:99)` 30 cells, 3-panel lockstep) Audit (`cap_a=200k`, `cap_c1=1.5M`, `cap_c2=1.5M`) of ALL `21,414` `CAT43` `RQ`/`Swap`/`MTB` Rules:**
  - Pinpoints the exact remaining coarse 1-card relaxation survivors across all `17,845` `CAT43` Reserve-Queue and `Swap(p, X)` rules.

## Calibration (Recovery Check)
3/3 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 PAR3 (27x3cyc) PL`: `status=1`
- `CALIB2 BAL_K4 (20x4cy) PRE`: `status=1`
- `CALIB3 COUPLED C2 RQ s=0`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT`/cSAT | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `PAR_KCYC_CAT43_PLAIN` | 9,890 | 9,890 | **100.00%** | 0 | 0 | 42.7s |
| `PAR_KCYC_CAT43_PRE` | 9,890 | 9,890 | **100.00%** | 0 | 0 | 50.5s |
| `PAR_KCYC_NC237_PLAIN` | 54,510 | 54,510 | **100.00%** | 0 | 0 | 148.7s |
| `PAR_KCYC_20U_PRNG10` | 65,940 | 65,940 | **100.00%** | 0 | 0 | 200.6s |
| **Subtotal Parallel `k`-Cycle** | **140,230** | **140,230** | **100.0000%** | **0** | **0** | **442.5s** |
| `C1C2_RQ_CAT43_ONLYB` | 3,569 | 3,563 | **99.83%** | 4 cSAT | 2 | 64.1s |
| `C1C2_RQ_CAT43_LOCTHENB` | 3,569 | 3,568 | **99.97%** | 1 cSAT | 0 | 28.7s |
| `C1C2_SWP_X82_CAT43` | 3,569 | 3,557 | **99.66%** | 2 cSAT | 10 | 35.6s |
| `C1C2_SWP_X27_CAT43` | 3,569 | 3,557 | **99.66%** | 3 cSAT | 9 | 42.7s |
| `C1C2_SWP_X41_CAT43` | 3,569 | 3,559 | **99.72%** | 2 cSAT | 8 | 45.8s |
| `C1C2_MTB_CAT43_ONLYB` | 3,569 | 3,216 | **90.11%** | 310 cSAT | 43 | 43.3s |
| **Grand Total** | **161,644** | **161,250** | **99.7563%** | **322 cSAT** | **72** | **728.0s** |

### Exact Remaining Coarse 1-Card Relaxation Survivors (`UNKNOWN`, Not Full-$p_t$ `SAT`)
- `C1C2_RQ_CAT43_ONLYB` (`4` rules, all at `s in {55, 69}` where `emit_let_pos in {27, 13}` smears 1-card masks): `(55, MUL_11)`, `(69, FARO_IN_INV)`, `(69, REV_HALF1)`, `(69, PILES_3_REV)` -> **100% excluded at `s=0` and all `s not in {55, 69}`**.
- `C1C2_RQ_CAT43_LOCTHENB` (`1` rule): `(69, FARO_IN)`.
- `C1C2_SWP_X82_CAT43` (`2` rules, all at `s=0`): `(0, MONGEAN_0)`, `(0, PILES_9_REV)`.
- `C1C2_SWP_X27_CAT43` (`3` rules, all at `s=0`): `(0, MONGEAN_0)`, `(0, PILES_3_REV)`, `(0, PILES_9_REV)`.
- `C1C2_SWP_X41_CAT43` (`2` rules, all at `s=0`): `(0, PILES_6_REV)`, `(0, PILES_9_REV)`.

## Scope & Limitations
- Excludes all `140,230/140,230 (100.0000%)` tested parallel-`k`-cycle / multi-layer wheel `U_0` rules with `0` CAP under Cluster-1 (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$).
- Closes `CAT43` Reserve-Queue to `99.83%`/`99.97%` and `CAT43` `Swap(p,X)` to `99.66–99.72%` under zero-stutter coupled C1+C2 1-card relaxation, isolating the exact `12` remaining coarse survivors (`5` RQ at `s=55,69` + `7` Swap at `s=0`) for exact full-$p_t$ audit; all `cSAT` and `CAP` remain strictly `UNKNOWN`.
