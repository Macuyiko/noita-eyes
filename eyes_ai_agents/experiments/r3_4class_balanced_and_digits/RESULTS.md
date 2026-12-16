# N1534: 4-Class XGAK — Punctuation/Digits High-Cap Closure & First-Ever Balanced 4-Class Sweep

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ commuting 4-Class XGAK, Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), bracketed `E1/W1` boundary spaces (`d=0,3,8`), `max_wlen=12`, base strides `[29..54]`:
  - **Part 1 (Sparse 4th Class — `<=2` in `H5+gapW`, `<=1` in `privE/gapE`, `vr<=3, cr<=5`):**
    - `4C_PUNCT6_ID_2M` (`N1521` `cap=2,000,000` closure): `PUNCT6=[27..32] -> id`, `TOP8 B` x `6` `(s_c,s_v)` rels x `26s` = `1,248` rules.
    - `4C_PUNCT4_IDB`: `PUNCT4=[27..30] (.,!?) -> {id, B}`, `TOP8 B` x `6` rels x `26s` x `2` = `2,496` rules (`cap=1.5M`).
    - `4C_DIGITS10`: `DIGITS10=[27..36] (0-9) -> {id, R^{2s}, B}`, `TOP4 B` x `4` rels x `26s` x `3` = `1,248` rules (`cap=1.5M`).
  - **Part 2 (First-Ever Balanced 4-Class XGAK — 3 non-sparse letter tiers + Space, shift-tracked exact `privE` + hash-table dedup, `cap=500k`):**
    - `U_0=R^{s0}, U_1=R^{s1}, U_2=R^{s2}, U_sp=B` across `TOP4 B` x `6` natural `(s0,s1,s2)` triples (`(s,0,2s), (s,0,-s), (s,2s,3s), (s,-s,2s), (s,s+1,s+2), (0,s,2s)`) x `26s` = `624` rules each:
      - `BAL4_THIRDS`: `{A-I(9), J-R(9), S-Z(8), Space}` (`r_max=(4,4,4)`).
      - `BAL4_QWERTY3`: `{TopRow(10), HomeRow(9), BotRow(7), Space}` (`r_max=(4,4,4)`).
      - `BAL4_MOD3`: `{p%3==1(9), p%3==2(9), p%3==0(8), Space}` (`r_max=(4,4,4)`).
      - `BAL4_VOW_COM_RARE`: `{Vowels(5), CommonCons(10), RareCons(11), Space}` (`r_max=(3,4,4)`).
- **Total:** `7,488` arbitrary-$P_0$ 4-Class rules (`929.2s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB 4C_DIGITS10 FO` (real digits in `privE`, `H5`, `gapE`): **`status=1`** (PASS)
- `CALIB BAL4_THIRDS FO`: **`status=1`** (PASS)
- `CALIB BAL4_QWERTY3 RV`: **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `4C_PUNCT6_ID_2M` (`cap=2M` closure of `N1521`) | 1,248 | 1,114 (89.26%) | 0 | 134 | 264.8s |
| `4C_PUNCT4_IDB` (`.,!?` -> `{id, B}`, `cap=1.5M`) | 2,496 | 2,106 (84.38%) | 0 | 390 | 361.1s |
| `4C_DIGITS10` (`0-9` -> `{id, R^{2s}, B}`, `cap=1.5M`) | 1,248 | 1,033 (82.77%) | 0 | 215 | 162.4s |
| `BAL4_THIRDS` (`A-I / J-R / S-Z`, `cap=500k`) | 624 | 198 (31.73%) | 0 | 426 | 66.9s |
| `BAL4_QWERTY3` (`Top / Home / Bot`, `cap=500k`) | 624 | 156 (25.00%) | 0 | 468 | 23.5s |
| `BAL4_MOD3` (`p mod 3`, `cap=500k`) | 624 | 224 (35.90%) | 0 | 400 | 26.3s |
| `BAL4_VOW_COM_RARE` (`V5 / C10 / R11`, `cap=500k`) | 624 | 152 (24.36%) | 0 | 472 | 24.4s |
| **Total (`N1534`)** | **7,488** | **4,983 (66.55%)** | **0** | **2,505** | **929.2s** |

## Scope Boundaries / Revisit Conditions
- `2,505` `CAP` rules (`739` in sparse 4th class, `1,766` in balanced 4-Class) remain `UNKNOWN` (not excluded).
- `4C_PUNCT6_ID_2M` resolved `681` of `N1521`'s `815` prior `CAP`s (`34.7% -> 89.26% NO`).
- Balanced 4-Class ran very fast (`23.5s–66.9s` at `cap=500k`), making `cap=3M–5M` closure immediately feasible.
- Unbracketed `d=0,3,8`, strides outside `[29..54]`, higher run lengths, non-commuting 4-Class, and other partitions remain outside scope.
