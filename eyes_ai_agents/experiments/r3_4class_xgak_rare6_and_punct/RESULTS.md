# N1521: First-Ever 4-Class XGAK Sweep (`{CommonCons, Vowels, Space, Rare6}` & `{Cons, Vowels, Space, Punct6}`, `3,944` Arbitrary-$P_0$ Rules)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** 4-Class XGAK with arbitrary unknown $P_0 \in S_{83}$, Cluster-1 exact 4-map solver (`H5+W1S+H1+H6 + W1[63:93)`, bracketed `E1/W1` space boundaries `d=0,3,8`, `vr<=3, cr<=5, max_wlen=12, cap=300,000`, sparse 4th class `<=2` in `H5+gapW` and `<=1` in `privE/gapE`, full 83-entry state deduplication):
  - **Part 1 (`4C_RARE6_TOP8`):** `Common15 -> R^{s_c}`, `Vowels5 -> R^{s_v}`, `Space -> B`, `Rare6 {j,k,q,v,x,z} -> U_3 in {id, R^{2s}, R^{-s}, B}` (`<=1` in `privW`) across `TOP8` catalog $B \times 4$ `(s_c, s_v)` relations (`V0, V2s, V-s, Vs+1`) $\times 26$ base strides $s \in [29..54]$ = `2,696` rules.
  - **Part 2 (`4C_PUNCT6_TOP8`):** `Cons21 -> R^{s_c}`, `Vowels5 -> R^{s_v}`, `Space -> B`, `Punct6 [27..32] -> id` (`0` in `privW`) across `TOP8` catalog $B \times 6$ `(s_c, s_v)` relations (`V0, C0, V2s, V-s, Vs+1, Vs-1`) $\times 26$ base strides $s \in [29..54]$ = `1,248` rules.
- **Script:** `r3_4class_xgak_rare6_and_punct.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
Both planted arbitrary-$P_0$ 4-Class calibrations passed before the sweep:
- `4C_RARE6` (`s=35/70/0, MONGEAN_0`, with real `j/k/q/v` in `privW, privE, H5, gapE`): `status=1` (`40.14s`, incl. JIT)
- `4C_PUNCT6` (`s=35/70/0, FARO_OUT`, with real punctuation in `privE, H5, gapE`): `status=1` (`1.90s`)

## Results (`259.4s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `4C_RARE6_TOP8` | `TOP8 B × 4 rels × 26 s × U_3` | 2,696 | 383 (14.21%) | 0 | 2,313 | 215.0s |
| `4C_PUNCT6_TOP8` | `TOP8 B × 6 rels × 26 s`, `U_punct=id` | 1,248 | 433 (34.70%) | 0 | 815 | 44.4s |
| **TOTAL** | **Parts 1 + 2** | **3,944** | **816 (20.69%)** | **0** | **3,128** | **259.4s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `816/3,944 (20.69%)` 4-Class rules (`383` `4C_RARE6`, `433` `4C_PUNCT6`, `0 SAT`).
- **UNKNOWN / Outside scope:** `3,128` `CAP` rules (`2,313` `4C_RARE6`, `815` `4C_PUNCT6`) remain UNKNOWN (higher caps or Cluster-3 cross-filtering can resolve them); `>2` sparse-class occurrences in `H5+gapW`, non-`TOP8` $B$, non-commuting letter classes, and general 4-class partitions outside scope.
