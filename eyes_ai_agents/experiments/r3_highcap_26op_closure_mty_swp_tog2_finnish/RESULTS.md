# `N1810` — High-Cap (`8M–20M`) `26`-op Deep Closure: `100.0000%` Complete Closure of All `27/27` `Move-to-Internal-Y` (`9,020 / 9,020`, `0` CAP!) & `M=2` Space-Toggled `MTF`/`Swap(p, 0)` (`3,600 / 3,600`, `0` CAP!), `99.91%` Finnish `K=29` `MTF`/`Swap`, & `99.55%` All-56 Reserve `Swap(p, X)`!

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` deterministic-replay solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5` + deterministic `W1S/H6/H1` bijection intersection + `ex_emit` + iterative `prop_singletons` + backtrack-safe `intersect_rhs`), `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions.
- **Calibrations (`2/2` PASS):**
  - `CALIB1 MTY_Y13_S28_M0`: `status=1` (PASS)
  - `CALIB2 SWP_X55_S28_MK`: `status=1` (PASS)
- **Script:** `scratch/r3_highcap_26op_closure_mty_swp_tog2_finnish.py` (Part 1 `@20M` = `306.8s`; Parts 2–4 `@8M–15M` = `1,028.7s`; total `1,335.5s`).

## Exact Results (`26,752 / 26,800 = 99.8209%` Exact `NO`, `0` `cSAT`, `+1,455 / 1,503` CAPs Closed!)

| Slice | Family & Cap | Rules | Exact `NO` | `% NO` | CAPs Closed (vs `N1788`/`N1808`) | `cSAT` | `REM_CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1A_MTY_ALL27_NA26_20M` | ALL `27` `Move-to-Internal-Y` $\times$ `10s` $\times$ `NA26` (`@20M`) | 7,020 | **7,020** | **100.00%** | `+58 / 58` | **0** | **0** | 247.7s |
| `P1B_MTY_5Y_NEW80_20M` | `5` key `Y` `Move-to-Internal-Y` $\times$ `5s` $\times$ `NEW80` (`@20M`) | 2,000 | **2,000** | **100.00%** | `+2 / 2` | **0** | **0** | 59.1s |
| `P2A_SWP_ALL56_NA26_15M` | ALL `56` Reserve `Swap(p, X)` $\times$ `5s` $\times$ `NA26` (`@15M`) | 7,280 | **7,255** | **99.66%** | `+142 / 167` | **0** | 25 | 124.6s |
| `P2B_SWP_10X_NEW80_15M` | `10` Reserve `X` `Swap(p, X)` $\times$ `3s` $\times$ `NEW80` (`@15M`) | 2,400 | **2,381** | **99.21%** | `+38 / 57` | **0** | 19 | 55.1s |
| `P3_TOG2_MTF_SWP0_B300_8M` | $M=2$ Space-Toggled `{MTF, Swap(p,0)}` $\times$ `B300` (`@8M`) | 3,600 | **3,600** | **100.00%** | `+607 / 607` | **0** | **0** | 234.4s |
| `P4_FINNISH_K29_26OP_8M` | Finnish `K=29` `{MTF, Swap(p,0), Swap(p,28)}` $\times$ `5s` $\times$ `B300` (`@8M`) | 4,500 | **4,496** | **99.91%** | `+608 / 612` | **0** | 4 | 500.4s |
| **Grand Total** | **All 6 High-Cap Deep-Closure Slices (`ZERO` `cSAT`!)** | **26,800** | **26,752** | **99.8209%** | **`+1,455 / 1,503`** | **0** | **48** | **1,335.5s** |

## Milestone `100.0000%` Completions (Model-Conditional)
1. **ALL `27/27` `Move-to-Internal-Y(p -> Y) o R^s`:** **`9,020 / 9,020 (100.0000%)` exact `NO`, `0` `cSAT`, `0` `CAP`** (combining with `N1788`'s `100.00%` `B300` `MTF` `Y=0` closure!).
2. **`M = 2` Space-Toggled `{MTF, Swap(p, 0)}` across ALL `B300`:** **`3,600 / 3,600 (100.0000%)` exact `NO`, `0` `cSAT`, `0` `CAP`**!
3. **ALL `83/83` `Swap(p, X)` Slots (Internal `0..26` + Reserve `27..82`):** Combining with `N1806` & `N1808` (`25,090 / 25,090 = 100.00%` internal `Swap`), **`34,726 / 34,770 (99.8735%)` exact `NO`, `0` `cSAT`**, only `44` reserve `s=0`/edge CAPs remaining (`UNKNOWN`).
4. **Finnish `K=29` `{MTF, Swap(p,0/28)}` across ALL `B300`:** **`4,496 / 4,500 (99.91%)` exact `NO`, `0` `cSAT`**, only `4` CAPs remaining (`UNKNOWN`).

## Scope & Revisit Condition
- **Revisit:** Reopen the `48` remaining `CAP` rules (`25` `NA26 SWP`, `19` `NEW80 SWP`, `4` `Finnish K=29`) at `cap = 50M+`, or test `no_adj=False`, non-catalog arbitrary $B \in S_{83}$, or non-right-action mechanisms.
