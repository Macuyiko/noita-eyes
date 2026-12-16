# `N1813` — Zero-Prose-Assumption (`ZFREE + NO_MAXWLEN + E1-AGNOSTIC`) Full `B300` State Machines, No-Space `K=26` (`100%`), Finnish `K=29`, First-Ever `ZFREE + OMIT_PREV_PLAINTEXT`, & `100.00%` `@15M` Closure of `N1805` `K=29` & `K=37` CAPs (`11,846 / 11,984 = 98.85%` Exact `NO`, `0` SAT!)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model:** Arbitrary unknown initial deck $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + W1[63:93)`) dropping ALL THREE linguistic/stutter caveats simultaneously:
  1. `no_adj = False` (`ZFREE`: arbitrary consecutive triggers `0, 0, 0` allowed),
  2. `max_wlen = 0` (`NO_MAXWLEN`: arbitrarily long triggerless runs $> 12$ allowed),
  3. `E1-AGNOSTIC` (zero `E1` stutter trigger-count assumptions),
  with exact singleton-exclusivity pruning (`_clear_singleton_arm`) inside `privW` & `privE`.
- **Seven Slices (`11,984` rules total):**
  1. `P1_ZFREE_B300_TOG234` (`3,600` rules `@1.5M`): `M=2, 3, 4` Trigger-Toggled (Letter-Stride + `{B, B^{-1}}`) $\times$ ALL `B300`.
  2. `P2_ZFREE_B300_P5_EVERY5` (`3,600` rules `@1.5M`): Period-5 (`NOITA`/`MAGIC`/`01234`/`041` + 3 stride schedules) & Every-5th $\times$ ALL `B300`.
  3. `P3_ZFREE_B300_NOSPACE_K26` (`1,500` rules `@1.5M`): No-Space `K=26` Letter-Trigger (`5` core zr strides) $\times$ ALL `B300` (**NO SPACE CHARACTER AT ALL!**).
  4. `P4_ZFREE_B300_FINNISH_K29` (`1,500` rules `@1.5M`): Finnish `K=29` (`A-Z+Ä,Ö+Space`, `5` core zr strides) $\times$ ALL `B300`.
  5. `P5_ZFREE_OMIT_PREV_SMALLS` (`1,134` rules `@2M`): First-ever `ZFREE + NO_MAXWLEN + E1-AGNOSTIC` Shift-Down `OMIT_PREV_PLAINTEXT` (`ord=[0..25], sp={0}`) across `NA26 x 9` small/zero strides `{0,1,2,5,13,27,35,41,82}` + `B300 x {0,1,2}`.
  6. `P6A_ZFREE_FIN_K29_NA26_15M` (`390` rules `@15M`): High-cap closure of all `11/11` `N1805` Finnish `K=29` `NA26` CAPs.
  7. `P6B_ZFREE_ALN_K37_NA26_15M` (`260` rules `@15M`): High-cap closure of all `135/135` `N1805` Alphanumeric `K=37` `NA26` CAPs.

## Mandatory Direct Planted Arbitrary-$P_0$ Calibrations (`3/3` PASS)
1. `CALIB1 ZFREE_OMIT_S5` (DUAL Shift-Down `OMIT_PREV` `s=5`, `16`-char triggerless run + `E1` mismatch): `strict=0, zfree=1` (PASS)
2. `CALIB2 ZFREE_NOSP_K26` (No-Space `K=26` letter-trigger, `0,0` + `16`-char run): `status=1` (PASS)
3. `CALIB3 ZFREE_TOG3_B300` (`M=3` Trigger-Toggled, `0,0` + `16`-char run): `status=1` (PASS)

## Exact Results (`1,545.8s` total, ZERO `SAT`)

| Slice | Family & Parameter Grid | Rules | Exact `NO` | `% NO` | `SAT` | `CAP` (`UNKNOWN`) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|
| `P1_ZFREE_B300_TOG234` | `M=2, 3, 4` Trigger-Toggled $\times$ ALL `B300` (`@1.5M`) | 3,600 | **3,600** | **100.00%** | **0** | **0** | 375.4s |
| `P2_ZFREE_B300_P5_EVERY5` | Period-5 & Every-5th $\times$ ALL `B300` (`@1.5M`) | 3,600 | **3,586** | **99.61%** | **0** | 14 | 392.9s |
| `P3_ZFREE_B300_NOSPACE_K26` | No-Space `K=26` Letter-Trigger $\times$ ALL `B300` (`@1.5M`) | 1,500 | **1,500** | **100.00%** | **0** | **0** | 153.0s |
| `P4_ZFREE_B300_FINNISH_K29` | Finnish `K=29` $\times$ ALL `B300` (`@1.5M`) | 1,500 | **1,416** | **94.40%** | **0** | 84 | 257.4s |
| `P5_ZFREE_OMIT_PREV_SMALLS` | First-ever `ZFREE` Shift-Down `OMIT_PREV` (`NA26` 9s + `B300` `{0,1,2}`, `@2M`) | 1,134 | **1,094** | **96.47%** | **0** | 40 | 189.7s |
| `P6A_ZFREE_FIN_K29_NA26_15M` | `N1805` Finnish `K=29` `NA26` (`@15M`, `+11/11` CAPs closed!) | 390 | **390** | **100.00%** | **0** | **0** | 38.9s |
| `P6B_ZFREE_ALN_K37_NA26_15M` | `N1805` Alphanumeric `K=37` `NA26` (`@15M`, `+135/135` CAPs closed!) | 260 | **260** | **100.00%** | **0** | **0** | 103.2s |
| **Grand Total** | **All 7 Zero-Prose-Assumption Slices (`ZERO SAT`)** | **11,984** | **11,846** | **98.8485%** | **0** | **138** | **1,545.8s** |

## Scope & Revisit Condition
- **Excluded (model-conditional, ZERO `no_adj`, ZERO `max_wlen`, ZERO `E1` stutter assumptions):** `11,846 / 11,984 (98.8485%)` exact `NO` with `0` `SAT`, including **`100.0000%` (`0` CAP)** closure of `ZFREE` `M=2..4` Trigger-Toggled `B300` (`3,600/3,600`), No-Space `K=26` `B300` (`1,500/1,500`), Finnish `K=29` `NA26` (`390/390`), and Alphanumeric `K=37` `NA26` (`260/260`, closing ALL `146/146` `K=29/37` `N1805` CAPs!), plus `99.61%` `ZFREE` `P5/Every5 B300`, `96.47%` `ZFREE` Shift-Down `OMIT_PREV`, and `94.40%` `ZFREE` Finnish `K=29 B300`.
- **Unresolved (`UNKNOWN`):** `138` `CAP` rules (`14` `P5/Every5 B300`, `84` Finnish `K=29 B300`, `40` `OMIT_PREV`).
- **Revisit:** Reopen the `138` `CAP`s at `cap=15M+`, or test arbitrary unstructured `B` in $S_{83}$ or non-right-action mechanisms.
