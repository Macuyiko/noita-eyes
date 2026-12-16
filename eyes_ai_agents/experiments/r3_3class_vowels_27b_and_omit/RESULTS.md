# N1520: Commuting 3-Class Vowel/Consonant XGAK — Remaining 27 Catalog $B$, English `V6 {a,e,i,o,u,y}`, Space-at-26, and Finnish 8-Vowel Next-12 Flagship $B$ (`27,060` Arbitrary-$P_0$ Rules — `98.81%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** Commuting 3-Class XGAK `{Consonants -> R^{s_c}, Vowels -> R^{s_v}, Space -> B}` across all 6 natural relations (`V_ZERO`, `C_ZERO`, `V_2x`, `V_NEG`, `V_Sp1`, `V_Sm1`) $\times$ all 82 strides, arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + W1[63:93)`, bracketed `E1/W1` spaces `d=0,3,8`, `vr<=3, cr<=5, max_wlen=12, cap=300,000`).
- **4 Slices (closing `N1319` revisit conditions):**
  1. `V5_REM27B_PLAIN`: Remaining `27` catalog $B$ (beyond `N1319`'s 16 flagship $B$) on `VOWELS_5` (`13,284` rules) — completes all `43/43` catalog $B$ across the 6 natural relations!
  2. `V6_AEIOUY_TOP8`: 6-vowel English partition `{a,e,i,o,u,y} = {1,5,9,15,21,25}` $\times$ `TOP8` $B$ (`3,936` rules).
  3. `V5_SP26_TOP8`: Space-at-26 layout (`a..z=[0..25]`, `V={0,4,8,14,20}`, `SP={26}`) $\times$ `TOP8` $B$ (`3,936` rules).
  4. `FIN8_NEXT12B`: Remaining `12` flagship $B$ (beyond `N1319`'s Top 4 $B$) on Finnish 8-Vowel `K=29` `{a,e,i,o,u,y,ä,ö}` (`5,904` rules) — completes all `16/16` flagship $B$!
- **Script:** `r3_3class_vowels_27b_and_omit.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
All 3 planted arbitrary-$P_0$ calibrations passed before the sweep:
- `V6_AEIOUY` (`s_c=35, s_v=70, MONGEAN_0`): `status=1` (`72,503` nodes)
- `V5_SP26` (`s_c=35, s_v=70, MONGEAN_0`): `status=1` (`44,381` nodes)
- `FINNISH8` (`s_c=35, s_v=70, FARO_OUT`): `status=1` (`138,773` nodes)

## Results (`357.0s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `V5_REM27B_PLAIN` | Remaining 27 catalog $B \times 6$ rels $\times 82 s$ | 13,284 | **13,272 (99.91%)** | 0 | 12 | 124.5s |
| `V6_AEIOUY_TOP8` | `V={a,e,i,o,u,y} \times$ `TOP8` $B \times 6$ rels $\times 82 s$ | 3,936 | **3,913 (99.42%)** | 0 | 23 | 38.6s |
| `V5_SP26_TOP8` | `SP=26 \times$ `TOP8` $B \times 6$ rels $\times 82 s$ | 3,936 | **3,910 (99.34%)** | 0 | 26 | 44.0s |
| `FIN8_NEXT12B` | Remaining 12 flagship $B \times 6$ rels $\times 82 s$ | 5,904 | **5,642 (95.56%)** | 0 | 262 | 149.9s |
| **TOTAL** | **All 4 slices** | **27,060** | **26,737 (98.81%)** | **0** | **323** | **357.0s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `26,737/27,060 (98.81%)` rules across all 4 slices (`0 SAT`).
- **UNKNOWN / Outside scope:** `323` `CAP` rules (`12` `V5_REM27B`, `23` `V6_AEIOUY`, `26` `V5_SP26`, `262` `FIN8_NEXT12B`) remain UNKNOWN; uncoupled `(s_c, s_v)` outside the 6 natural relations on rem-27 $B$/`V6`/`SP26`/`FIN8_NEXT12B`, `OMIT_PREV`, and arbitrary non-catalog $B \in S_{83}$ outside scope.
