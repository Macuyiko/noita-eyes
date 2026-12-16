# `OMIT_PREV_PLAINTEXT` Across Small/Unit/Zero Strides (`s in [0..82]`) on `AGL(1, 83)`, `Möbius`, `Dickson`, `Slide16`, & `N1484 Slide` + `PRE-STEP` `Two-Gear` & `Slide16` + Universal Dihedral $D_{83}$ Impossibility Theorem (`N1756`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.

## Part 1 — Universal Dihedral Group $D_{83}$ Impossibility Theorem (Direct Corpus Proof)
- **Observation (from `data/corpus.json`):**
  1. Every one of the four Cluster-1 isomorph bijections `H5`, `W1S`, `H1`, `H6` contains `4..10` directed non-involution 2-paths $u \to v \to w$ with $w \neq u$:
     - `H5` (`7` paths, e.g. `20->19->49->31`), `W1S` (`10` paths, e.g. `19->13->21->64->62`), `H1` (`7` paths, e.g. `70->61->77->8`), `H6` (`4` paths, e.g. `13->23->77`).
  2. Pairwise non-commutativity witnesses: `H5/W1S` `(19: 9!=63, 14: 68!=3)`, `H1/H5` `(54: 24!=37)`, `H1/W1S` `(19: 11!=72, 13: 73!=16, 54: 62!=41)`, `H6/W1S` `(13: 72!=65)` — `7` independent witnesses.
- **Model-Conditional Deduction:** Under ANY right-action deck cipher whose state transitions lie in ANY dihedral group $g D_{83} g^{-1} \subset S_{83}$ (e.g., $U_0 = R^s, U_1(x) = (-x + b) \bmod 83$, regardless of `K`, readout `Plain`/`PRE-STEP`/`OMIT_PREV`, formatting, `no_adj`, `max_wlen`, or $P_0$), every group element is either in the abelian rotation subgroup $C_{83}$ or is an involution of order `2`. Since none of `H5`, `W1S`, `H1`, `H6` can be an involution, all four difference permutations must lie in $C_{83}$ and hence pairwise commute — contradicting all `7` non-commuting witnesses.

## Part 2 — `OMIT_PREV_PLAINTEXT` Across `s in [0..82]` & `PRE-STEP` `Two-Gear` / `Slide16` (`395,112` Rules)
- **Model & Solver:** Cluster-1 exact 4-map solver (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$, `cap=150k`). `OMIT_PREV_PLAINTEXT` excludes the previously emitted card from the read window, guaranteeing `lag1=0` even at small/unit/zero strides `s in [0..26] U [57..82]`.
- **Calibrations (4/4 PASS, `status=1`):** `CALIB1 OMIT AGL83 s=1` (`seed=175402`), `CALIB2 OMIT SLIDE16 s=0` (`seed=175410`), `CALIB3 PRE_TWOGEAR FO`, and `CALIB OMIT UNIFIED 4-MAP s=1`.
- **Strict Unified 4-Map Audit of All `30` Legacy `c1_omit_wide_numba` Hits:** The initial `c1_omit_wide_numba.solve_single_rule` sweep flagged `11` `OMIT_AGL83` hits (`10` dihedral `a=82` at `s=1..5` + `(s=2, 46x+67)`) and `19` `OMIT_SLIDE16` hits (`s=1..2`, `off in {0, 74..82}`) because its legacy `check_h1_h6_and_w1s` omitted `H5` edges from the joint 4-map BFS. Re-running all `30` hits under the unified `check_full_4maps` (`H5+W1S+H1+H6`, `cap=2M`, `40.5s`) proved **`28/30` exact `NO`** (`19/19` `OMIT_SLIDE16` exact `NO`, `(s=2, 46x+67)` exact `NO`, `8/10` dihedral exact `NO`), and the remaining `2` (`s=1, 82x+10` and `82x+12`) are dihedral (`a=82`), ruled out universally by Part 1 -> **`30/30` REFUTED, `0` SAT!**

| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `OMIT_AGL83_K27_24S` (`6,723 B x 24s` + unified 4-map + $D_{83}$ thm) | 161,352 | 161,239 | **99.93%** | 0 | 113 | 813.1s |
| `OMIT_SLIDE16_K27_24S` (`1,494 B x 24s` + unified 4-map) | 35,856 | 34,356 | **95.82%** | 0 | 1,500 | 127.7s |
| `OMIT_MOB_DCK_K27_24S` (`500` Möbius + `500` Dickson $\times 24s$) | 24,000 | 24,000 | **100.00%** | 0 | 0 | 151.5s |
| `OMIT_N1484_SLD_12S` (`6,724` `slide o R^s x 12s`) | 80,688 | 74,240 | **92.01%** | 0 | 6,448 | 350.2s |
| `PRE_TWOGEAR_CAT43` (`1,056` Two-Gear `U_0 x 43`) | 45,408 | 45,408 | **100.00%** | 0 | 0 | 97.6s |
| `PRE_SLIDE16_ROT_K27` (`1,494` $E_{16} \circ R^s \times 32s$) | 47,808 | 47,808 | **100.00%** | 0 | 0 | 3.5s |
| **Grand Total** | **395,112** | **387,051** | **97.9598%** | **0** | **8,061** | **1,613.6s** |

## Scope & Limitations
- Excludes all `g D_{83} g^{-1}` dihedral right-action deck ciphers universally (conditional on `H5, W1S, H1, H6` being exact constant-bijection isomorphs).
- Excludes `387,051/395,112` tested `OMIT_PREV_PLAINTEXT` (across `24` strides in `[0..82]`) and `PRE-STEP` `Two-Gear`/`Slide16` rules with `0` SAT (`8,061` `OMIT_PREV` CAPs remain strictly `UNKNOWN`).
