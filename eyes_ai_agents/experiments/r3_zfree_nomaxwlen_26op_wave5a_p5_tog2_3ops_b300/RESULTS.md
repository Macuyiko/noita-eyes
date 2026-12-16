# Experiment Results: Wave 5A `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` 2-Stage Exact Full-$p_t$ Closure of `P5` Period-5, `TOG2` 2-Bank, & Full `B300` `{Swap(p,26), Move(p->13), Move(p->82)}`

**Ledger ID:** `N2243`
**Script:** `r3_zfree_nomaxwlen_26op_wave5_p5_tog2_b300_exact.py` (`P1`–`P3` completed; `P4` `K=26/29/31 B300` deferred to Wave 5B with higher `s2_weight` for `MTF` at `K=29/31`)
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Zero prose assumptions (`ZFREE`: `no_adj=False`, `NO_MAXWLEN`: `max_wlen=0`, `E1`-agnostic, independent unknown starting decks $(P_{W1,33}, P_{E2,39}) \in S_{83}^2$ — zero common-reset assumption!), exact 2-Stage Full-$p_t$ (`W1S`-First table-driven Stage-1 + Backward-Forward & MRV Stage-2 + Independent Physical Deck Replay Verification across all 4 Cluster-1 overlaps `W1S, H5[5:], H6, H1`), `@8M / 25k, s2_weight=20`.
- **`P5` (Period-5 Step-Clocked):** All 4 Cluster-1 overlaps (`W1S` shift 30, `H5` shift 5, `H6` shift 10, `H1` shift 35) satisfy $\gcd(30, 5, 10, 35) = 5$, locking phase `ph(k) = k % 5`; all 5 cyclic phase rotations of each 5-stride tuple are tested exhaustively.
- **`TOG2` (Space-Toggled 2-Bank):** Toggles bank `bk ^= 1` after every space (`z=0`); sweeps both initial banks `bk_{W1,32} in {0, 1}` and enforces exact bank equality at `W1S`, `H5`, `H6`, and `H1`.

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`3/3` PASS w/ Verified Physical Deck Replay!)

| Calibration | Mechanism (`[0,0]` + `16`-letter run) | Strict (`w12, noadj`) | ZFREE Exact 2-Stage |
|---|---|---:|---:|
| `CALIB1_ZFREE_P5_SWP0_DUAL` | `P5` `Swap(p,0) o (R^27,R^28,R^35,R^41,R^55)`, `MONGEAN_0` | `0` (PASS) | **`1` (`s2=1`, PASS)** |
| `CALIB2_ZFREE_TOG2_MTF_DUAL` | `TOG2` `MTF(p) o (R^28,R^41)`, `MILK_FWD` (even `W1S` spaces) | `0` (PASS) | **`1` (`s2=1`, PASS)** |
| `CALIB3_ZFREE_K29_MTF_DUAL` | Finnish `K=29` `MTF(p) o R^35`, `MONGEAN_0` | — | **`1` (`s2=160`, PASS)** |

## Exact Full-$p_t$ Sweep Results (`2,202.8s` total for `P1`–`P3`)

| Slice | Description | Rules (`@8M/25k`) | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Leaks Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_P5_6OPS_NA26` | Period-5 `P5`: `{MTF, Swap(p,0/26/82), Move(p->13), RQ_ONLYB}` x `15` schedules (`3` tuples x `5` phases) x `NA26` | `2,340` | **`2,340`** | **`100.00%`** | `0` | **`0`** | `98,500` | `361.4s` |
| `P2_ZFREE_TOG2_6OPS_NA26` | Space-Toggled 2-Bank `TOG2`: `6` ops x `12` `(s0,s1)` bank pairs x `NA26` (both init banks) | `1,872` | **`1,871`** | **`99.95%`** | `0` | `1` | `55,052` | `398.4s` |
| `P3_ZFREE_3OPS_B300` | Full `B300` `{Swap(p,26), Move(p->13), Move(p->82)}` x `4` core strides `(27,28,35,41)` x `B300` | `3,600` | **`3,600`** | **`100.00%`** | `0` | **`0`** | `517,272` | `1,443.0s` |
| **GRAND TOTAL (WAVE 5A)** | **First-ever `ZFREE+NO_MAXWLEN+IND-P0` `P5`, `TOG2`, & `B300` 3-Ops** | **`7,812`** | **`7,811`** | **`99.9872%`** | **`0`** | **`1`** | **`670,824`** | **`2,202.8s`** |

## Scope & Interpretation
- **100.0000% Zero-CAP `ZFREE + NO_MAXWLEN + IND-P0` Closure** of Period-5 Step-Clocked `P5` (`2,340/2,340`) AND Full `B300` `{Swap(p,26), Move(p->13), Move(p->82)}` (`3,600/3,600`), plus `99.95%` (`1,871/1,872`, `1` CAP) on Space-Toggled 2-Bank `TOG2`!
- **Combined Cumulative `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + IND-P0` 26-op Record (`N1822 + N1825 + N1826 + N1828 + N2243`):** **`44,793 / 44,884 (99.7973%)` exact full-$p_t$ `NO`, `0` `TRUE_SAT`, `10,298,492` Stage-2 leaks refuted!**
- The single `CAP` in `P2` remains strictly `UNKNOWN`. `P4` (`B300` `K=26, K=29, K=31`) is split into Wave 5B with bounded `s2_weight=500` on `MTF`.
