# `N1806` — Seven Brand-New `26`-op Self-Organizing Deck Cipher Families: `100.0000%` Closure of All `27/27` Internal `Swap(p, Y)` (`9,440 / 9,440`, `0` cSAT, `0` CAP!) + `Pancake-Flip`, `Suffix-Flip`, `Transpose-Right`, `Shift-Swap`, `Mirror-Swap`, & `Inverse-MTF`

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Shared-$P_0$ coupled `W1[1:96) + E2[1:106)` deterministic-replay 1-card bitmask solver (`W1[1:25) == E2[1:25)` exact shared $P_{25}$ + lockstep `H5` + deterministic `W1S/H6/H1` bijection intersection + `ex_emit` + iterative `prop_singletons` + backtrack-safe `intersect_rhs`), `K=27`, `no_adj=True`, `max_wlen=12`, zero header/stutter assumptions, cap=`1,000,000` nodes/rule.
- **Seven 0%-Prior-Coverage `26`-op Families (`20,290` rules):**
  1. `SWAP_INTERNAL_Y`: `Swap(p, Y) o R^s` for ALL `27` internal slots `Y in [0..26]` (incl. Swap-with-Front `Swap(p, 0)` at small zero-repeat strides `s in {1, 2, 5, 13}` + `0` + `[27..56]` across `B300`, plus all `26` remaining `Y in [1..26]` $\times$ `10` core strides $\times$ `NA26` — completing all `83/83` `Swap(p, X)` slots alongside `N1775`/`N1788`!).
  2. `PANCAKE_FLIP`: Reverse prefix `[0..p]` then `R^s` (incl. small zero-repeat strides `1,2,3,5,13` across `B300`).
  3. `SUFFIX_FLIP`: Reverse suffix `[p..26]` then `R^s` (incl. `s=60..82` across `NA26 + NEW80`).
  4. `TRANSPOSE_RIGHT`: `Swap(p, p+1) o R^s` across `NA26 + NEW80`.
  5. `SHIFT_SWAP(d)`: `Swap(p, p+d) o R^s` ($d \in \{2, 27, 41\}$) across `NA26 + NEW80`.
  6. `MIRROR_SWAP(M)`: `Swap(p, 26-p) o R^s` & `Swap(p, 82-p) o R^s` across `NA26 + NEW80`.
  7. `INV_MTF`: Move slot `0` to slot `p` (shifting `[1..p]` left by `-1`) then `R^s` across `NA26 + NEW80`.

## Direct Planted Arbitrary-$P_0$ Calibrations (`8/8` PASS)
1. `CALIB1 SWAP_FRONT_Y0_S1` (`Swap(p, 0) o R^1`, `MONGEAN_0`): `status=1` (PASS)
2. `CALIB2 SWAP_INT_Y13_S28` (`Swap(p, 13) o R^28`, `MILK_FWD`): `status=1` (PASS)
3. `CALIB3 PANCAKE_S5` (`Pancake-Flip [0..p] o R^5`, `MONGEAN_0`): `status=1` (PASS)
4. `CALIB4 SUFFIX_FLIP_S82` (`Suffix-Flip [p..26] o R^82`, `MILK_FWD`): `status=1` (PASS)
5. `CALIB5 TRANSP_RIGHT_S30` (`Swap(p, p+1) o R^30`, `MONGEAN_0`): `status=1` (PASS)
6. `CALIB6 OPP_SWAP41_S28` (`Swap(p, p+41) o R^28`, `MILK_FWD`): `status=1` (PASS)
7. `CALIB7 MIRROR82_S35` (`Swap(p, 82-p) o R^35`, `MONGEAN_0`): `status=1` (PASS)
8. `CALIB8 INV_MTF_S28` (`Inv-MTF o R^28`, `MILK_FWD`): `status=1` (PASS)

## Exact Results (`3,479.0s` total, `@cap=1M`)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | Coarse `1`-Card `cSAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1A_SWAP_FRONT_Y0_B300` | `Swap(p, 0) o R^s` (`NA26 x 35s` incl. `0,1,2,5,13` + `NEW80 x 10s` + `NC194 x 5s`) | 2,680 | **2,680** | **100.00%** | **0** | **0** | 228.1s |
| `P1B_SWAP_INT_Y1..26_NA26` | ALL `26` remaining internal `Swap(p, Y)` (`Y=1..26`) $\times$ `10s` $\times$ `NA26` | 6,760 | **6,760** | **100.00%** | **0** | **0** | 2.4s |
| `P2_PANCAKE_FLIP_B300` | `Pancake-Flip [0..p] o R^s` (`NA26 x 35s` + `NEW80 x 10s` + `NC194 x 5s`) | 2,680 | 203 | 7.57% | 773 | 1,704 | 1,773.1s |
| `P3_SUFFIX_FLIP_NA26_NEW80` | `Suffix-Flip [p..26] o R^s` (`NA26 x 35s` incl. `60..82` + `NEW80 x 10s`) | 1,710 | 246 | 14.39% | 138 | 1,326 | 1,069.2s |
| `P4_TRANSPOSE_RIGHT` | `Swap(p, p+1) o R^s` (`NA26 x 30s` + `NEW80 x 10s`) | 1,580 | 53 | 3.35% | 1,224 | 303 | 28.3s |
| `P5_OPP_SHIFT_SWAP_D2_27_41` | `Swap(p, p+d) o R^s` ($d \in \{2,27,41\}$, `NA26 x 10s` + `NEW80 x 5s`) | 1,980 | 31 | 1.57% | 1,797 | 152 | 58.8s |
| `P6_MIRROR_SWAP_26_82` | `Swap(p, 26-p)` & `Swap(p, 82-p) o R^s` (`NA26 x 10s` + `NEW80 x 5s`) | 1,320 | 13 | 0.98% | 1,250 | 57 | 47.5s |
| `P7_INV_MTF_NA26_NEW80` | `Inverse-MTF o R^s` (`NA26 x 30s` + `NEW80 x 10s`) | 1,580 | 15 | 0.95% | 1,516 | 49 | 75.4s |
| **Grand Total** | **All 8 Slices (`9,440/9,440 = 100.00%` on ALL `27/27` Internal `Swap(p, Y)`!)** | **20,290** | **10,001** | **49.2903%** | **6,698** | **3,591** | **3,479.0s** |

## Scope & Revisit Condition
- **Excluded (model-conditional):** `10,001` exact `NO` rules — highlighted by **`100.0000%` (`9,440 / 9,440`, `0` cSAT, `0` CAP) exact closure of ALL `27/27` internal `Swap(p, Y)` slots** (including `Swap-with-Front Swap(p, 0)` across `B300` & small zero-repeat strides `1,2,5,13`), which combined with `N1788`'s `56` reserve `Swap(p, X)` closures pushes `Swap(p, X)` across ALL `83/83` slots to `16,553 / 16,720 (99.00%)` exact `NO`, `0` cSAT!
- **Coarse `1`-card `cSAT` (`6,698`) & `CAP` (`3,591`) in `P2..P7`:** Over-approximation leaks / `UNKNOWN` due to non-singleton `c_t` emission (`P4..P7`) or internal `[0..26]` reversal smearing (`P2..P3`) — **NOT** full-$p_t$ witnesses and **NOT** exclusions.
- **Revisit:** Reopen `P2..P7` coarse `cSAT`/`CAP` rules with a backward-forward / 2-card / full-$p_t$ solver, or test `no_adj=False`, `K != 27`, or non-catalog arbitrary $B \in S_{83}$.
