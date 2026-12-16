# Experiment Results: Wave 6 `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` 64-Bit Full-$p_t$ Closure of First-Ever `K = 37` Guarded-37 Self-Organizing Decks (All `10` Guarded Strides `37..46` + `B300`) & 6 Composite / Dual-Action `26`-op Decks

**Ledger ID:** `N2245`
**Script:** `r3_zfree_nomaxwlen_k37_and_composite_26op_exact.py` (`P1`, `P2`, `P3`, `P4A`, `P4B` completed cleanly in `7,810.9s`; `P5_ZFREE_OMIT_SWP_B300` at `s=0, s2w=50` stalled in Stage-2 and was cancelled to keep `P5` cleanly separate and free cores for `AGL(5, 2)`)
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Zero prose assumptions (`ZFREE`: `no_adj=False`, `NO_MAXWLEN`: `max_wlen=0`, `E1`-agnostic, independent unknown starting decks $(P_{W1,33}, P_{E2,39}) \in S_{83}^2$ — zero common-reset assumption!), upgraded **64-bit (`uint64`) Stage-2 Exact Full-$p_t$** Backward-Forward + MRV + Independent Physical Deck Replay engine supporting alphabet widths up to `K <= 63` across all 4 Cluster-1 overlaps (`W1S, H5[5:], H6, H1`).

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`3/3` PASS w/ Verified Physical Deck Replay!)

| Calibration | Mechanism (uses high slots up to `p=36` + `[0,0]` + `16`-letter run) | Strict (`w12, noadj`) | ZFREE Exact 2-Stage |
|---|---|---:|---:|
| `CALIB1_ZFREE_K37_SWP0_DUAL` | `K=37` `Swap(p,0) o R^38`, `MONGEAN_0` | `0` (PASS) | **`1` (`s2=1`, PASS)** |
| `CALIB2_ZFREE_K37_RQ_DUAL` | `K=37` `Reserve-Queue ONLYB o R^41`, `MILK_FWD` | `0` (PASS) | **`1` (`s2=1`, PASS)** |
| `CALIB3_ZFREE_COMP_LRU_DUAL` | Composite `26`-op **LRU-FIFO** (`MTF + Move(26->82)`) `o R^28`, `MONGEAN_0` | `0` (PASS) | **`1` (`s2=106`, PASS)** |

## Exact Full-$p_t$ Sweep Results (`7,810.9s` total across 5 completed slices)

| Slice | Description | Rules | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Leaks Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_K37_SWP_RQ_10S_NA26` | `K=37` `{Swap(p,0/36/82), RQ_ONLYB, RQ_LOCTHENB}` x **ALL `10` guarded strides `37..46`** x `NA26` (`@8M/25k, s2w=20`) | `1,300` | **`1,300`** | **`100.00%`** | `0` | **`0`** | `51,330` | `1,362.3s` |
| `P2_ZFREE_K37_MOVE_10S_NA26` | `K=37` `{MTF(0), Move(p->18/36/82)}` x **ALL `10` guarded strides `37..46`** x `NA26` (`@4M/5k, s2w=500`) | `1,040` | `527` | `50.67%` | `0` | `513` | `2,203,451` | `5,762.7s` |
| `P3_ZFREE_K37_3OPS_B300` | Full `B300` `K=37` `{Swap(p,0), Swap(p,82), RQ_ONLYB}` x `4` core guarded strides `(37,38,39,41)` x `B300` (`@8M/25k, s2w=20`) | `3,600` | **`3,600`** | **`100.00%`** | `0` | **`0`** | `0` | `137.5s` |
| `P4A_ZFREE_COMP_SWP_NA26` | 3 Composite Swap `26`-ops (`Swap(p,0)+Swap(27,82)`, `Swap(p,0)+Rev(27..82)`, `Swap(p,26)+Swap(0,82)`) x `8s` x `NA26` | `624` | **`624`** | **`100.00%`** | `0` | **`0`** | `0` | `1.9s` |
| `P4B_ZFREE_COMP_MTF_NA26` | 3 Composite MTF `26`-ops (`MTF+Swap(1,82)`, **LRU-FIFO `MTF+Move(26->82)`**, `MTF+Rev(27..82)`) x `8s` x `NA26` | `624` | **`616`** | **`98.72%`** | `0` | `8` | `143,002` | `546.5s` |
| **GRAND TOTAL (WAVE 6)** | **First-Ever `K=37` Guarded-37 + Composite `26`-op Decks (`3/5` slices `100.00%` zero-CAP!)** | **`7,188`** | **`6,667`** | **`92.7518%`** | **`0`** | **`521`** | **`2,397,783`** | **`7,810.9s`** |

## Scope & Interpretation
- **100.0000% Zero-CAP `ZFREE + NO_MAXWLEN + IND-P0` Closure** of **`K = 37` Guarded-37 `Swap` & `Reserve-Queue`** across **all `10/10` guarded strides `37..46`** (`1,300/1,300`) AND **full `B300`** (`3,600/3,600` in just `137.5s`!), PLUS **100.0000% (`624/624` in `1.9s`)** on Composite Swap `26`-ops and **`98.72%` (`616/624`)** on Composite MTF `26`-ops (including LRU-FIFO Cache)!
- **Combined Cumulative `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + IND-P0` Self-Organizing Deck Record (`N1822 + N1825 + N1826 + N1828 + N2243 + N2244 + N2245`):** **`61,548 / 62,392 (98.6473%)` exact full-$p_t$ `NO`, `0` `TRUE_SAT`, `15,847,863` Stage-2 leaks refuted!**
- All `521` `CAP`s (`513` in `K=37 Move`, `8` in `Composite MTF`) and the cancelled `P5` `OMIT_PREV B300` slice remain strictly `UNKNOWN`.
