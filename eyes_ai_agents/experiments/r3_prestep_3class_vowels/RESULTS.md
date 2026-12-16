# N1526: `PRE-STEP` (Step-First, Emit-Second) Commuting 3-Class Vowel/Consonant XGAK (`15,744` Arbitrary-$P_0$ Rules — `98.89%` Exact NO)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** `PRE-STEP` (step-first, emit-second: $P \leftarrow P \circ U(p); c = P[p]$) Commuting 3-Class XGAK `{Consonants -> R^{s_c}, Vowels -> R^{s_v}, Space -> B}` with arbitrary unknown $P_0 \in S_{83}$. Algebraically exact gauge reduction to shifted slot masks $\text{SP}_{\text{pre}} = \{B[0]\}$, $V_{\text{pre}} = \{(p + s_v) \bmod 83 : p \in V\}$, $C_{\text{pre}} = \{(p + s_c) \bmod 83 : p \in C\}$ (preserving all 4 Cluster-1 bijective isomorphs `H5+W1S+H1+H6 + W1[63:93)` while shifting the read slots differently for every `(B, s_c, s_v)`).
- **Solver:** Cluster-1 exact 4-map solver (`bracketed E1/W1 spaces d=0,3,8`, `vr<=3, cr<=5, max_wlen=12, cap=300,000`), across all 6 natural `(s_c, s_v)` relations (`V_ZERO, C_ZERO, V_2x, V_NEG, V_Sp1, V_Sm1`) $\times$ all `82` strides:
  1. `PRE_V5_FLAG16`: English `VOWELS_5` (`K=27`) $\times$ all `16` flagship $B$ = `7,872` rules.
  2. `PRE_V6_TOP8`: English `VOWELS_6 {a,e,i,o,u,y}` $\times$ `TOP8` $B$ = `3,936` rules.
  3. `PRE_FIN8_TOP8`: Finnish 8-Vowel (`K=29`) $\times$ `TOP8` $B$ = `3,936` rules.
- **Script:** `r3_prestep_3class_vowels.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$, Direct Step-First Encryption)
Both planted arbitrary-$P_0$ direct `PRE-STEP` calibrations passed before the sweep:
- `PRE_V5_M0` (`s=35/70, MONGEAN_0`): `status=1` (`7,788` nodes)
- `PRE_FIN8_FO` (`s=35/70, FARO_OUT`): `status=1` (`17,232` nodes)

## Results (`259.8s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `PRE_V5_FLAG16` | `VOWELS_5 × FLAG16 × 6 rels × 82 s` | 7,872 | **7,855 (99.78%)** | 0 | 17 | 132.9s |
| `PRE_V6_TOP8` | `VOWELS_6 × TOP8 × 6 rels × 82 s` | 3,936 | **3,922 (99.64%)** | 0 | 14 | 53.4s |
| `PRE_FIN8_TOP8` | `FINNISH_8 × TOP8 × 6 rels × 82 s` | 3,936 | **3,792 (96.34%)** | 0 | 144 | 73.3s |
| **TOTAL** | **All 3 slices** | **15,744** | **15,569 (98.89%)** | **0** | **175** | **259.8s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `15,569/15,744 (98.89%)` `PRE-STEP` 3-Class rules (`0 SAT`).
- **UNKNOWN / Outside scope:** `175` `CAP` rules (`17` `PRE_V5`, `14` `PRE_V6`, `144` `PRE_FIN8`) remain UNKNOWN; remaining 27 catalog $B$, uncoupled `(s_c, s_v)` outside the 6 natural relations, `OMIT_PREV`, and arbitrary non-catalog $B \in S_{83}$ outside scope.
