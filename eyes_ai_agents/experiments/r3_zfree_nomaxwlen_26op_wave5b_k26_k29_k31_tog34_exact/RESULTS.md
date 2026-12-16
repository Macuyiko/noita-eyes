# Experiment Results: Wave 5B `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` 2-Stage Exact Full-$p_t$ Closure of `TOG3`, `TOG4`, & Full `B300` No-Space `K=26`, Finnish `K=29`, & Punctuated `K=31`

**Ledger ID:** `N2244`
**Script:** `r3_zfree_nomaxwlen_26op_wave5b_k26_k29_k31_tog34_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).
**Model Scope:** Zero prose assumptions (`ZFREE`: `no_adj=False`, `NO_MAXWLEN`: `max_wlen=0`, `E1`-agnostic, independent unknown starting decks $(P_{W1,33}, P_{E2,39}) \in S_{83}^2$ — zero common-reset assumption!), exact 2-Stage Full-$p_t$ (`W1S`-First table-driven Stage-1 + Backward-Forward & MRV Stage-2 + Independent Physical Deck Replay Verification across all 4 Cluster-1 overlaps `W1S, H5[5:], H6, H1`).
- **`TOG3` / `TOG4` (Space-Toggled 3-Bank / 4-Bank `26`-op):** Bank advances `bk = (bk + 1) % nbk` on every space (`z=0`); sweeps ALL `init_bk in {0..nbk-1}` exhaustively and enforces exact bank equality across `W1S, H5, H6, H1`.
- **`B300` `K=26 / K=29 / K=31`:** Full `300`-shuffle (`NA26 + NEW80 + NC194`) closure of No-Space `K=26`, Finnish `K=29`, and Punctuated `K=31` for both `Swap(p,0)` (`@8M/25k, s2w=20`) and `MTF(p)` (`@4M/10k, s2w=200` on `K=26`; `@4M/5k, s2w=500` on `K=29/31`).

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`2/2` PASS w/ Verified Physical Deck Replay!)

| Calibration | Mechanism (`[0,0]` + `16`-letter run) | Strict (`w12, noadj`) | ZFREE Exact 2-Stage |
|---|---|---:|---:|
| `CALIB1_ZFREE_TOG3_SWP0` | `TOG3` `Swap(p,0) o (R^27,R^35,R^41)`, `MONGEAN_0` (`6=0 mod 3` `W1S` spaces) | `0` (PASS) | **`1` (`s2=1`, PASS)** |
| `CALIB2_ZFREE_K31_SWP0` | Punctuated `K=31` `Swap(p,0) o R^37`, `MILK_FWD` | — | **`1` (`s2=1`, PASS)** |

## Exact Full-$p_t$ Sweep Results (`5,169.3s` total)

| Slice | Description | Rules | Exact `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Leaks Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_TOG3_6OPS_NA26` | `TOG3` 3-Bank: `6` ops x `10` triples x `NA26` (`@8M/25k`) | `1,560` | **`1,560`** | **`100.00%`** | `0` | **`0`** | `20,850` | `96.9s` |
| `P2_ZFREE_TOG4_6OPS_NA26` | `TOG4` 4-Bank: `6` ops x `10` quads x `NA26` (`@8M/25k`) | `1,560` | **`1,560`** | **`100.00%`** | `0` | **`0`** | `12,040` | `83.6s` |
| `P3_ZFREE_K26_SWP0_B300` | No-Space `K=26` `Swap(p,0)` x `4s` x `B300` (`@8M/25k`) | `1,200` | **`1,200`** | **`100.00%`** | `0` | **`0`** | `0` | `21.2s` |
| `P4_ZFREE_K26_MTF_B300` | No-Space `K=26` `MTF(p)` x `4s` x `B300` (`@4M/10k, s2w=200`) | `1,200` | **`1,200`** | **`100.00%`** | `0` | **`0`** | `54,470` | `163.7s` |
| `P5_ZFREE_K29_SWP0_B300` | Finnish `K=29` `Swap(p,0)` x `4s` x `B300` (`@8M/25k`) | `1,200` | **`1,200`** | **`100.00%`** | `0` | **`0`** | `0` | `7.4s` |
| `P6_ZFREE_K29_MTF_B300` | Finnish `K=29` `MTF(p)` x `4s` x `B300` (`@4M/5k, s2w=500`) | `1,200` | `1,147` | `95.58%` | `0` | `53` | `935,586` | `1,802.7s` |
| `P7_ZFREE_K31_SWP0_B300` | Punctuated `K=31` `Swap(p,0)` x `4s` x `B300` (`@8M/25k`) | `1,200` | **`1,200`** | **`100.00%`** | `0` | **`0`** | `0` | `8.3s` |
| `P8_ZFREE_K31_MTF_B300` | Punctuated `K=31` `MTF(p)` x `4s` x `B300` (`@4M/5k, s2w=500`) | `1,200` | `1,021` | `85.08%` | `0` | `179` | `2,128,642` | `2,944.9s` |
| **GRAND TOTAL (WAVE 5B)** | **8 `ZFREE+NO_MAXWLEN+IND-P0` Slices (`6/8` at `100.00%`!)** | **`10,320`** | **`10,088`** | **`97.7519%`** | **`0`** | **`232`** | **`3,151,588`** | **`5,169.3s`** |

## Scope & Interpretation
- **100.0000% Zero-CAP `ZFREE + NO_MAXWLEN + IND-P0` Closures** on **6 of 8 slices**: `TOG3` (`1,560/1,560`), `TOG4` (`1,560/1,560`), No-Space `K=26` `Swap+MTF` (`2,400/2,400`), Finnish `K=29` `Swap(p,0)` (`1,200/1,200`), and Punctuated `K=31` `Swap(p,0)` (`1,200/1,200`)!
- **Combined Cumulative `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + IND-P0` 26-op Record (`N1822 + N1825 + N1826 + N1828 + N2243 + N2244`):** **`54,881 / 55,204 (99.4149%)` exact full-$p_t$ `NO`, `0` `TRUE_SAT`, `13,450,080` Stage-2 leaks refuted!**
- All `232` `CAP`s (`53` in `K=29 MTF`, `179` in `K=31 MTF`) remain strictly `UNKNOWN`.
