# Experiment Results: Wave 4 Zero-Prose-Assumption (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0`) Complete All-`56/56` Reserve `Move(p -> X)` (Finishing ALL `83/83` Move-to-Slot!), `NONROT64` `Swap`/`RQ`/`MTF`, & `N1811 P4` `NONROT64` `@25M` Closure (`22,375 / 22,464 = 99.60%`, `0` `TRUE_SAT/cSAT`)

**Ledger ID:** `N1828`
**Script:** `r3_zfree_nomaxwlen_26op_wave4_all56mtx_nonrot64_exact.py`
**Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed).

## Mandatory Direct Planted Arbitrary-$P_0$ DUAL Calibrations (`2/2` PASS w/ Verified Physical Deck Replay)

| Calibration | Mechanism (`[0,0]` + 16-letter run) | Old Strict (`no_adj, max_wlen=12`) | New Table-Driven `W1S`-First 2-Stage Exact |
|---|---|---:|---|
| `CALIB1_ZFREE_MTX82_DUAL` | `Move(p -> 82) o R^35`, `MONGEAN_0` | `0` (rejected) | **`1` (`s2=4`, VERIFIED!)** |
| `CALIB2_ZFREE_RQ_NR_DUAL` | `Reserve-Queue ONLYB o NONROT64[0]`, `MILK_FWD` | `0` (rejected) | **`1` (`s2=1`, VERIFIED!)** |

## Exact Results (`8,505.4s` total, `ZERO TRUE_SAT`, `ZERO cSAT`, **`4,093,433`** Stage-2 Leaks Refuted!)

| Slice | Family & Cap | Rules | Exact `NO` | `% NO` | `SAT/cSAT` | `CAP` | Stage-2 Refuted | Time |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_ALL56_MTX_NA26` | **ALL `56/56` Reserve `Move(p->X)` (`X=27..82`)** x `4s` x `NA26` (`ZFREE`, `@8M/25k`) | `5,824` | **`5,824`** | **`100.00%`** | `0` | **`0`** | `2,873,944` | `4,039.9s` |
| `P2_ZFREE_SWAP_NONROT64_NA26` | `{Swap(p,0), Swap(p,26), Swap(p,82)}` o `NONROT64` x `NA26` (`ZFREE`, `@8M/25k`) | `4,992` | `4,990` | `99.96%` | `0` | `2` | `70,799` | `826.2s` |
| `P3_ZFREE_RQ_NONROT64_NA26` | `Reserve-Queue {ONLYB, LOCTHENB}` o `NONROT64` x `NA26` (`ZFREE`, `@8M/25k`) | `3,328` | `3,324` | `99.88%` | `0` | `4` | `100,250` | `621.3s` |
| `P4_ZFREE_MTF_NONROT64_NA26` | `MTF(p)` o `NONROT64` x `NA26` (`ZFREE`, `@4M/5k`, `s2w=500`) | `1,664` | `1,585` | `95.25%` | `0` | `79` | `1,048,440` | `1,846.5s` |
| `P5_N1811_NONROT64_25M` | `N1811 P4` `NONROT64` `no_adj` (`1,528` pre`@500k` -> `@25M`) | `6,656` | `6,652` | `99.94%` | `0` | `4` | — | `1,008.6s` |
| **GRAND TOTAL** | **All 5 Wave-4 Slices** | **`22,464`** | **`22,375`** | **`99.6038%`** | **`0`** | **`89`** | **`4,093,433`** | **`8,505.4s`** |

## Historic Milestones Completed
- **100.0000% ZERO-CAP `ZFREE + NO_MAXWLEN + E1-AGNOSTIC + INDEPENDENT-P_0` CLOSURE OF ALL `83 / 83` `Move(p -> X)` (`X = 0..82`)** across `NA26` (`N1826 P2` `2,808/2,808` + `N1828 P1` `5,824/5,824` = **`8,632 / 8,632 = 100.0000%, 0 CAP`!**)!
- **BOTH ALL `83/83` `Swap(p, X)` (`8,632/8,632 = 100%, 0 CAP`) AND ALL `83/83` `Move(p -> X)` (`8,632/8,632 = 100%, 0 CAP`)** are now **100.0000% CLOSED** with **ZERO `no_adj`, ZERO `max_wlen`, ZERO `E1` stutter, AND ZERO shared-$P_0$ assumptions**!
- **`N1811` `26`-op State Machines & `NONROT64` (`21,056` rules):** combined with `N1821`, **`21,052 / 21,056 (99.9810%, 0 cSAT, only 4 CAPs remaining)`**!
- Combined `ZFREE + NO_MAXWLEN + IND-P0` `26`-op–`30`-op (`N1822 + N1825 + N1826 + N1828 P1–P4`): **`36,982 / 37,072 (99.7572%)` exact full-$p_t$ `NO`, `0` `TRUE_SAT`, `90` CAP**, **`9,627,668` Stage-2 leaks refuted**!
- All `89` remaining CAPs remain strictly `UNKNOWN`.
