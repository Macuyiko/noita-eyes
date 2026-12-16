# N1528: Bracketed Non-Commuting 3-Class Vowel/Consonant XGAK (`FLAG240`, Cyclic-Space, and 1-Swap-Perturbed Vowel Step — `8,814` Arbitrary-$P_0$ Rules)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** Non-Commuting 3-Class XGAK `{Consonants -> R^s, Vowels -> U_V, Space -> U_sp}` (`VOWELS_5`, Plain `K=27`, arbitrary $P_0 \in S_{83}$, ZERO commutation assumed anywhere; `MAX_AE = 10,000` direct non-commuting `privE` store; Cluster-1 exact 4-map solver `H5+W1S+H1+H6 + W1[63:93)`, bracketed `E1/W1` spaces `d=0,3,8`, `vr<=3, cr<=5, max_wlen=12`, `s in [29..54]`, `cap=300,000`).
- **3 Slices:**
  1. `NC3C_FLAG240_CV`: All $16 \times 15 = 240$ ordered distinct flagship `(U_V, U_sp)` pairs $\times 26 s = 6,240$ rules (improving `N1342`'s `1.6%` exact NO to `18.78%`!).
  2. `NC3C_CYCLIC_SP`: `16` flagship $U_V \times$ cyclic $U_{\text{sp}} \in \{R^0, R^1, R^{2s}, R^{-s}\} \times 26 s = 1,664$ rules (improving `N1342`'s `16.7%` to `33.59%`!).
  3. `NC3C_SWAP_VOWEL` (0%-tested): 1-swap-perturbed vowel step $U_V = R^s \circ \operatorname{swap}(0, j)$ ($j \in \{1,2,5,10,26,41,82\}$) $\times U_{\text{sp}} \in \{R^0, R^1, \text{MONGEAN\_0}, \text{FARO\_OUT}, \text{REV}\} \times 26 s = 910$ rules.
- **Script:** `r3_noncomm_3class_bracketed.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$, Non-Commuting)
All 3 planted arbitrary-$P_0$ non-commuting calibrations passed before the sweep:
- `NC_FO_M0` ($U_V = \text{FARO\_OUT}, U_{\text{sp}} = \text{MONGEAN\_0}$): `status=1` (`21.74s`, incl. JIT)
- `NC_REV_R1` ($U_V = \text{REV}, U_{\text{sp}} = R^1$): `status=1` (`0.01s`)
- `NC_SWP1_M0` ($U_V = R^{35} \circ \operatorname{swap}(0,1), U_{\text{sp}} = \text{MONGEAN\_0}$): `status=1` (`0.63s`)

## Results (`441.8s` wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `NC3C_FLAG240_CV` | `240` ordered flagship `(U_V, U_sp) × 26 s` | 6,240 | 1,172 (18.78%) | 0 | 5,068 | 321.7s |
| `NC3C_CYCLIC_SP` | `16 U_V × 4` cyclic `U_sp × 26 s` | 1,664 | 559 (33.59%) | 0 | 1,105 | 93.9s |
| `NC3C_SWAP_VOWEL` | `7` swap-vowels $\times 5 U_{\text{sp}} \times 26 s$ | 910 | **809 (88.90%)** | 0 | 101 | 26.2s |
| **TOTAL** | **All 3 slices** | **8,814** | **2,540 (28.82%)** | **0** | **6,274** | **441.8s** |

## Exact Exclusion Scope & Limitations
- **Excluded (arbitrary $P_0 \in S_{83}$):** `2,540/8,814 (28.82%)` non-commuting 3-Class rules (`88.90%` on `NC3C_SWAP_VOWEL`, `0 SAT`) within bracketed `d=0,3,8` and `vr<=3, cr<=5` scope.
- **UNKNOWN / Outside scope:** `6,274` `CAP` rules remain UNKNOWN (non-commuting `privE` has `~6,000` uncollapsed arms); unbracketed `d=0,3,8`, strides outside `[29..54]`, `OMIT_PREV`, and non-catalog `(U_V, U_sp)` outside scope.
