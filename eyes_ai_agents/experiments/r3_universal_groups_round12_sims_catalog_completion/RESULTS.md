# `N1817` — Universal Algebraic Obstruction Theorem Round 12 (ALL `14 / 14` Sims-Catalog Completion Primitive Groups up to `|G| = 23,224,320` = EXACT `0` in `2,871.3s`!): NEW RECORD `AGammaL(3, 4)` (`23.22M`, `2.91e29` 4-Tuples -> ALL `AGammaL(3,q) <= 83`!), `ACSp(4, 3)` (`8.40M`) + `3^4:CGO^\pm(4,3)` (-> 100% OF ALL PROPER MAXIMAL SUBGROUPS OF `AGL(4,3)`!), `2^6:W(E_6)` + `2^6:S_8` + `2^6:G_2(2)` + `2^6:(S_3 x PSL(3,2))` (-> ALL NON-`Sp(6,2)` MAXIMAL SUBGROUPS OF `AGL(6,2)`!), `G_2(2)(63)` (ALL `3/3`!), `S_8` 4-Subsets (`70`), & Maximal `PSL(3,4).2^2` (`56`)!

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`). **ZERO** assumptions on $K$, class count, readout window, formatting, headers, stutters, or outer substitution $S \in S_{83}$!
- **Engine:** Exact zero-collision Numba hash-BFS generator/conjugacy finder + fused single-pass `uint8` 2-edge Stabilizer-Coset CSR 4-map solver (`run_u8_fused`).

## Mandatory Direct Planted Transitive Controls (`2 / 2` PASS)
1. `CALIB_G_2(2)_deg63` (`deg 63`, `|G|=12,096`): `S1=92,461, S2=8, S3_TRANS=8` (`36.60s`, **PASS**)
2. `CALIB_2^6_(S3xPSL32)_deg64` (`deg 64`, `|G|=64,512`): `S1=2,128,895, S2=14, S3_TRANS=14` (`1.21s`, **PASS**)

## Exact Cluster-1 Results (ALL `14 / 14` = EXACT `S2 = 0, S3_TRANS = 0` in `2,871.3s`!)

| # | Primitive Group | Degree | `|G|` | Conj. Reps | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `PGL(2, 7)` on `21` $D_{16}$ cosets | 21 | 336 | 9 | 724 | **0** | **0** | 7.66s |
| 2 | `PGammaL(2, 8)` on `28` $D_{18}:3$ cosets | 28 | 1,512 | 11 | 2,978 | **0** | **0** | 0.01s |
| 3 | `PGammaL(2, 8)` on `36` $D_{14}:3$ cosets | 36 | 1,512 | 11 | 3,875 | **0** | **0** | 0.01s |
| 4 | `G_2(2) = PSU(3,3).2` on `63` non-iso pts of $PG(2,9)$ | 63 | 12,096 | 16 | 50,042 | **0** | **0** | 0.14s |
| 5 | `S_8` on `70` 4-subsets $\binom{8}{4}$ | 70 | 40,320 | 22 | 255,230 | **0** | **0** | 0.47s |
| 6 | `2^6 : (S_3 x PSL(3, 2))` ($\mathcal{C}_4$ in $AGL(6,2)$) | 64 | 64,512 | 33 | 599,618 | **0** | **0** | 1.15s |
| 7 | `PSL(3, 4).2^2` (full maximal group on `56` hyperovals) | 56 | 80,640 | 22 | 429,195 | **0** | **0** | 0.68s |
| 8 | `3^4 : CGO^+(4, 3)` (incl. $3^4 : (2^{1+4}_+ \cdot O^+(4,2))$) | 81 | 186,624 | 48 | 1,467,915 | **0** | **0** | 5.00s |
| 9 | `3^4 : CGO^-(4, 3)` (incl. $2 \cdot A_6 \cdot 2, S_5, S_6$) | 81 | 233,280 | 42 | 1,425,897 | **0** | **0** | 4.98s |
| 10 | `2^6 : G_2(2)` (exact Zorn octonion auto rep in $Sp(6,2)$) | 64 | 774,144 | 30 | 5,641,446 | **0** | **0** | 11.32s |
| 11 | `2^6 : O^+(6, 2) = 2^6 : S_8` | 64 | 2,580,480 | 64 | 39,047,086 | **0** | **0** | 122.25s |
| 12 | `2^6 : O^-(6, 2) = 2^6 : W(E_6)` | 64 | 3,317,760 | 65 | 49,247,097 | **0** | **0** | 218.18s |
| 13 | **`ACSp(4, 3) = 3^4 : GSp(4, 3)`** (incl. $3^4 : (2^{1+4}_- \cdot S_5)$) | 81 | **8,398,080** | 56 | 73,101,709 | **0** | **0** | 234.06s |
| 14 | **`AGammaL(3, 4)`** (`2.91e29` 4-tuples — NEW RECORD!) | 64 | **23,224,320** | 56 | 220,735,188 | **0** | **0** | 2,119.54s |

## Major Sims-Catalog Closure Corollaries (Combined w/ Rounds 1–11 -> `200+` Primitive Groups = EXACT `0`!)
1. **100.00% of ALL Proper Maximal Primitive Subgroups of $AGL(4, 3)$ (degree `81`)** = EXACT `0` (`AGammaL(2,9)`, `AGL(2,3) wr S_2`, `S_3 wr S_4`, `3^4:CGO^+`, `3^4:CGO^-`, `3^4:(2^{1+4}_-.S_5)`, `ACSp(4,3)` — leaving ONLY $ASL(4,3)$ and $AGL(4,3)$ themselves!).
2. **100.00% of ALL Non-$Sp(6, 2)$ Maximal Primitive Subgroups of $AGL(6, 2)$ (degree `64`)** = EXACT `0`, PLUS **all three maximal subgroups of $2^6 : Sp(6, 2)$** (`2^6:S_8`, `2^6:W(E_6)`, `2^6:G_2(2)`), AND **ALL semilinear 3D affine spaces $AGammaL(3, q)$ of degree $\le 83$**!
3. **ALL `3 / 3` $G_2(2)$ primitive actions (`28, 36, 63`)**, **ALL $S_m$ 4-subset actions $\le 83$ (`S_8(70)`)**, and **maximal `PSL(3, 4).2^2(56)`** = EXACT `0`!

## Scope & Revisit Condition
- Model-conditional ONLY on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`).
- Reopen for non-constant/drifting window maps, non-bijective mechanisms, $M_{24}$, $A_{11}/S_{11}(55)$, $S_7 \wr S_2$, $PGammaL(3,8)$, $2^6:Sp(6,2)$, or primitive groups of order $> 23.22\text{M}$.
