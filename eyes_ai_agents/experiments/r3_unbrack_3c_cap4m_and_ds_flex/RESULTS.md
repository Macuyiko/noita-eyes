# N1537: Unbracketed `3-Class` (`cap=4M`, Zero `d=0,3,8` Space Pinning) & Double-Space `3-Class` XGAK

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model:** Arbitrary-$P_0 \in S_{83}$ Plain `K=27` commuting `3-Class` XGAK (`U_c0=R^{s0}, U_c1=R^{s1}, U_sp=B`), Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), `max_wlen=12`, full 83-entry dedup, `6` natural `(s0, s1)` relations:
  - **Part 1 (Unbracketed `3-Class` at `cap=4,000,000` — ZERO `d=0,3,8` space pinning!):** Directly addresses `N1530`'s primary caveat (`18.91%` NO at `cap=500k`) and tests the first-ever unbracketed non-vowel `3-Class` partitions across `TOP4` flagship `B` (`MONGEAN_0, FARO_OUT, REV, PILES_3_FWD`) x `6` rels x `28` base strides (`[29..54] U {27, 56}`) = `672` rules x `4` = `2,688` rules:
    - `UNBRACK_V5_4M` (`VOWELS_5`, `r0=5, r1=3`)
    - `UNBRACK_ETAO_4M` (`ETAOIN6`, `r0=6, r1=5`)
    - `UNBRACK_ALPH_4M` (`ALPH_HALVES`, `r0=6, r1=6`)
    - `UNBRACK_EVEN_4M` (`EVEN_ODD`, `r0=6, r1=6`)
  - **Part 2 (Double-Space `max_adj_sp=2`, `<=3` spaces in `privE`, bracketed `d=0,3,8`):**
    - `DS3C_V5_T8_1.5M`: `N1524` `cap=1.5M` closure (`TOP8 B` x `6` rels x `26s [29..54]` = `1,248` rules).
    - `DS3C_ALPH_T4`, `DS3C_EVEN_T4`, `DS3C_ETAO6_T4`: `TOP4 B` x `6` rels x `28s` = `672` rules each (`cap=500k`).
- **Total:** `5,952` arbitrary-$P_0$ 3-Class rules (`1,017.4s`).

## Mandatory Planted Arbitrary-$P_0$ Calibrations
- `CALIB UNBRACK ETAO6 FO` (with **letters** at `d=0, 3, 8`): **`unbrack=1, brack_ctrl=0`** (PASS — proves genuine unbracketed coverage!)
- `CALIB DS3C ALPH FO` (with **real double spaces `"  "`** in `privE`, `H5`, and `gapE`): **`status=1`** (PASS)

## Results
| Family | Rules | Exact `NO` | `SAT` | `CAP` (UNKNOWN) | Time |
|---|---:|---:|---:|---:|---:|
| `UNBRACK_V5_4M` (zero `d=0,3,8` pin, `cap=4M`) | 672 | 625 (93.01%) | 0 | 47 | 297.2s |
| `UNBRACK_ETAO_4M` (zero `d=0,3,8` pin, `cap=4M`) | 672 | 560 (83.33%) | 0 | 112 | 200.5s |
| `UNBRACK_ALPH_4M` (zero `d=0,3,8` pin, `cap=4M`) | 672 | 632 (94.05%) | 0 | 40 | 178.8s |
| `UNBRACK_EVEN_4M` (zero `d=0,3,8` pin, `cap=4M`) | 672 | 607 (90.33%) | 0 | 65 | 187.2s |
| `DS3C_V5_T8_1.5M` (`N1524` `cap=1.5M` closure) | 1,248 | 1,248 (100.00%) | 0 | 0 | 75.2s |
| `DS3C_ALPH_T4` (`max_adj_sp=2`, `cap=500k`) | 672 | 650 (96.73%) | 0 | 22 | 25.6s |
| `DS3C_EVEN_T4` (`max_adj_sp=2`, `cap=500k`) | 672 | 644 (95.83%) | 0 | 28 | 25.9s |
| `DS3C_ETAO6_T4` (`max_adj_sp=2`, `cap=500k`) | 672 | 619 (92.11%) | 0 | 53 | 27.0s |
| **Total (`N1537`)** | **5,952** | **5,585 (93.83%)** | **0** | **367** | **1,017.4s** |

## Scope Boundaries / Revisit Conditions
- `367` `CAP` rules (`264` unbracketed, `103` double-space non-vowel) remain `UNKNOWN` (not excluded).
- `UNBRACK_V5_4M` lifted unbracketed `VOWELS_5` from `18.91%` (`N1530`) to **`93.01%`** exact `NO`, and `DS3C_V5_T8_1.5M` closed all `104` prior `N1524` `CAP`s (`1,248/1,248 = 100.00%` exact `NO`).
- Non-`TOP4`/`TOP8` `B`, strides outside `[29..54] U {27,56}`, uncoupled `(s0,s1)`, `OMIT_PREV`, and arbitrary partitions remain outside scope.
