# N1524: Slide/Prefix-Reverse-Perturbed Letter Steps (`U_0 = R^s o pop(0)->j` & `R^s o rev(0,k)`) + Double-Space Commuting 3-Class Vowel/Consonant (`68,224` Arbitrary-$P_0$ Rules — `99.82%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Solver:** Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + W1[63:93)`, arbitrary unknown $P_0 \in S_{83}$, Plain `K=27`, `max_wlen=12`):
  1. **`U0_POP0_SLIDE_16U1`:** 2-Class with 1-card-slide-perturbed letter step $U_0 = R^s \circ \operatorname{pop}(0)\to j$ ($j \in [2..82], s \in [29..54]$) $\times$ `{8 cuts R^c + TOP8 catalog B}` = `33,696` rules (`no_adj=True, cap=150k`).
  2. **`U0_REV0_PREF_16U1`:** 2-Class with prefix-reverse-perturbed letter step $U_0 = R^s \circ \operatorname{rev}(0, k)$ ($k \in [3..82], s \in [29..54]$) $\times$ `{8 cuts R^c + TOP8 catalog B}` = `33,280` rules (`no_adj=True, cap=150k`).
  3. **`3C_DBL_SPACE_TOP8`:** Double-Space Commuting 3-Class Vowel/Consonant (`no_adj_sp=False`, `max_adj_sp=2`, `<=3` spaces in `privE`, `vr<=3, cr<=5, cap=300k`) across `VOWELS_5` $\times$ `TOP8` $B \times 6$ natural `(s_c, s_v)` relations $\times 26$ base strides $s \in [29..54]$ = `1,248` rules.
- **Script:** `r3_u0_slide_rev_and_3class_ds.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
All 3 planted arbitrary-$P_0$ calibrations passed before the sweep:
- `U0_SLIDE_M0` ($U_0 = R^{35} \circ \operatorname{pop}(0)\to 17$, `MONGEAN_0`): `status=1`
- `U0_REV_R1` ($U_0 = R^{35} \circ \operatorname{rev}(0, 10)$, $R^1$): `status=1`
- `3C_DBL_SPACE` (`s=35/70, MONGEAN_0`, with real `"  "` double spaces in `privE`, `H5`, `gapE`): `status=1`

## Results (`182.9s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `U0_POP0_SLIDE_16U1` | $j \in [2..82] \times 26 s \times 16 U_1$ | 33,696 | **33,696 (100.0000%)** | 0 | **0** | 42.1s |
| `U0_REV0_PREF_16U1` | $k \in [3..82] \times 26 s \times 16 U_1$ | 33,280 | **33,263 (99.9489%)** | 0 | 17 | 57.7s |
| `3C_DBL_SPACE_TOP8` | `TOP8 B × 6 rels × 26 s`, `max_adj_sp=2` | 1,248 | **1,144 (91.67%)** | 0 | 104 | 83.1s |
| **TOTAL** | **All 3 slices** | **68,224** | **68,103 (99.8226%)** | **0** | **121** | **182.9s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `68,103/68,224 (99.8226%)` rules (`100.0000%` on `U0_POP0_SLIDE_16U1`, `99.95%` on `U0_REV0_PREF_16U1`, `91.67%` on `3C_DBL_SPACE_TOP8`, `0 SAT`).
- **UNKNOWN / Outside scope:** `121` `CAP` rules (`17` `U0_REV0_PREF`, `104` `3C_DBL_SPACE_TOP8`) remain UNKNOWN; strides outside `[29..54]`, `OMIT_PREV`, non-`TOP8` $B$, and `max_adj_sp >= 3` outside scope.
