# `N1812` — 2-Stage Exact Full-$p_t$ & Backward-Forward Verification Audit: `100.00%` Exact Closure of ALL `90/90` `N1775` `Move-to-X(p)` Survivors (All `17/17` `9P_cSAT`s Refuted!), ALL `5/5` `N1749` `CAT43` Reserve-Queue & `6/7` `Swap` Survivors, `NA26` `Move-to-Back`, & `99.45%` Pure `s=0` All-`56` `Move-to-X(p)` (`1,566 / 1,606 = 97.51%` Exact `NO`, `0` TRUE_SAT!)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` **2-Stage Exact Full-$p_t$ Verification Solver** (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + `H5/W1S/H1/H6` bijection & exact plaintext equality coupling, `K=27`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions):
  - **Stage 1 (`adv_tbl`):** Exact table-driven `T_fwd[27, 83]` coupled DFS with **zero-smearing** singleton-$p_t$ steps + `prop_singletons` + `intersect_rhs` + `H5/W1S/H6/H1`.
  - **Stage 2 (`verify_full_pt`):** Invoked at EVERY `idx == 79` leaf (never returns coarse 1-card `cSAT`!). Runs iterative **Backward-Forward Fixed-Point Propagation** (`T_fwd`/`T_bwd` + $p_k$-domain filtering + bidirectional `H5/W1S/H1/H6` mask & $p_k$ sync + `prop_singletons`), followed by **MRV Full-$p_t$ Branching** (prioritizing coupled `H5/W1S/H6/H1` variables) and an **Independent Exact Physical Deck $P_0 \in S_{83}$ Replay Check** across all `176` emissions!
  - Return codes: `0` = `100%` exact `NO` (no coarse leaks possible), `1` = `100%` physically verified arbitrary-$P_0$ full-$p_t$ witness, `2` = `CAP` (`UNKNOWN`).

## Mandatory Direct Planted Arbitrary-$P_0$ Full-$p_t$ Calibrations (`4/4` PASS with Physical $P_0$ Replay)
1. `CALIB1_MTX_X41_S28` (`Move-to-41(p) o R^28`, `MONGEAN_0`): `status=1` (`s2_calls=3`, PASS)
2. `CALIB2_RQ_S0_M0` (`Reserve-Queue ONLY_B s=0`, `MONGEAN_0`): `status=1` (`s2_calls=1`, PASS)
3. `CALIB3_SWP_X27_S0_P9R` (`Swap(p, 27) s=0`, `PILES_9_REV`): `status=1` (`s2_calls=2`, PASS)
4. `CALIB4_MTB_X82_S28` (`Move-to-Back X=82 o R^28`, `MONGEAN_0`): `status=1` (`s2_calls=1`, PASS)

## Exact Results (`441.2s` total, ZERO `TRUE_SAT`)

| Slice | Target Set & Budget | Rules | Exact Full-$p_t$ `NO` | `% NO` | `TRUE_SAT` | `CAP` | Stage-2 Coarse Leaks Refuted | Wall |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `P1_N1775_MTX90_EXACT` | ALL `90` `N1775` `Move-to-X(p)` `W1/E2` coarse survivors (incl. ALL `17` `9P_cSAT`s & `41` `9P_CAP`s, `@8M/25k`) | 90 | **90** | **100.00%** | **0** | **0** | 0 (all killed by tighter Stage 1!) | 54.2s |
| `P2_N1749_RQ5_SWP7_EXACT` | ALL `12` `N1749` `CAT43` `RQ` (`5`) & `Swap` (`7`) coarse survivors (`@30M/25k`) | 12 | **11** | **91.67%** | **0** | 1 | 0 (`SWP_X27_s0_PILES_9_REV` sole CAP) | 68.6s |
| `P3_NA26_MTB_ALL83S_EXACT` | ALL `48` `W1/E2` coarse `cSAT`s of `NA26` `Move-to-Back (X=82)` across all `83` strides `s=0..82` (`@4M/15k`) | 48 | **17** | **35.42%** | **0** | 31 | **1,972** | 36.2s |
| `P4_NA26_MTX_ALL56_S0_4M` | Pure `s=0` ALL-`56` reserve `Move-to-X(p)` (`X=27..82`) $\times$ `NA26` (`@4M/10k`) | 1,456 | **1,448** | **99.45%** | **0** | 8 | 0 | 34.3s |
| **Grand Total** | **All 4 Exact Full-$p_t$ Audit Slices (`ZERO TRUE_SAT`)** | **1,606** | **1,566** | **97.5093%** | **0** | **40** | **1,972** | **441.2s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):**
  - **ALL `90 / 90 (100.00%, 0 CAP)`** `N1775` `Move-to-X(p)` `W1/E2` coarse survivors — **eliminating 100% of all `17` remaining `9P_cSAT` rules (`ZERO` `cSAT` across all `9,680` `N1775` `Move-to-X(p)` rules!)**.
  - **ALL `5 / 5 (100.00%)`** remaining `N1749` `CAT43` Reserve-Queue (`ONLY_B` + `LOC_THEN_B`) coarse survivors (`s=55 MUL_11`, `s=69 FARO_IN_INV / REV_HALF1 / PILES_3_REV / FARO_IN`) and **`6 / 7`** remaining `N1749` `CAT43` `Swap(p, X)` coarse survivors — leaving **ZERO `cSAT`** across ALL `17,845` `CAT43` `RQ + Swap` rules (sole remaining `CAP`: `SWP_X27_s0_PILES_9_REV`, `s2=0`).
  - **`1,448 / 1,456 (99.45%)`** pure `s=0` ALL-`56` reserve `Move-to-X(p)` $\times$ `NA26` (only `8` `CAP`s remain) and **`17 / 48`** `NA26` `Move-to-Back` coarse `cSAT`s (refuting `1,972` Stage-1 coarse leaks via exact Stage-2 Backward-Forward Fixed-Point + MRV verification).
- **Unresolved (`UNKNOWN`):** `40` `CAP` rules (`1` `SWP_X27_s0_PILES_9_REV`, `31` `MTB` non-zero-repeat strides, `8` `MTX s=0`).
- **Revisit:** Reopen the `40` `CAP`s at higher budget (`50M+`), extend the tighter `adv_tbl` solver to close `N1775`'s non-zero-stride `MTX` CAPs, or test `no_adj=False`, `K != 27`, arbitrary unstructured `B`, or non-right-action mechanisms.
