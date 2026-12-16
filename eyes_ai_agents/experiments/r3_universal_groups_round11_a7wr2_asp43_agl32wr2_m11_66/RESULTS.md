# `N1815` — Universal Algebraic Obstruction Theorem Round 11 (ALL `9 / 9` Primitive Groups up to `|G| = 12,700,800` = EXACT `0`!): COMPLETES ALL `4 / 4` Sporadic Mathieu $M_{11}$ Actions (`deg 66`), `PSL(3, 4).2` (`56` Hyperovals), `ASp(4, 3)` (`deg 81`, `4.20M`), & ALL Non-Alt/Sym Product-Action (`PA`) Wreath Squares of Degree $\le 83$ up to `A_7 wr S_2` (`|G| = 12.70M`)!

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5: W1[29:57) <-> E2[34:62)`, `W1S: W1[33:66) <-> W1[63:96)`, `H1: E2[39:71) <-> E2[74:106)`, `H6: W1[60:87) <-> E2[70:97)`). **ZERO** assumptions on $K$, class count, readout window, formatting, headers, stutters, or outer substitution $S \in S_{83}$!
- **Engine:** Exact zero-collision Numba hash-BFS generator/conjugacy finder + fused single-pass `uint8` 2-edge Stabilizer-Coset CSR 4-map solver (`run_u8_fused`).
- **Scripts:** `scratch/r3_universal_groups_round11_a7wr2_asp43_agl32wr2_m11_66.py` (groups `1..6` + `CALIB1/2`) and `scratch/r3_universal_groups_round11b_asp43_pgam28wr2_a7wr2.py` (`CALIB_deg81` + groups `7..9`).

## Mandatory Direct Planted Transitive Controls (`3 / 3` PASS)
1. `CALIB_M_11_deg66` (`deg 66`, `|G|=7,920`): `S1=41,701, S2=11, S3_TRANS=11` (`14.82s`, **PASS**)
2. `CALIB_PSL(3,4).2_hov_deg56` (`deg 56`, `|G|=40,320`): `S1=297,359, S2=28, S3_TRANS=28` (`0.28s`, **PASS**)
3. `CALIB_deg81_AGam1_9_wr_S2` (`deg 81`, `|G|=41,472`): `S1=125,143, S2=70,664, S3_TRANS=32` (`357.31s`, **PASS**)

## Exact Cluster-1 Results (ALL `9 / 9` = EXACT `S2 = 0, S3_TRANS = 0`!)

| # | Primitive Group | Degree | `|G|` | Conj. Reps | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | `M_11` on `66` cosets of $S_5$ (`S(4,5,11)` 5-blocks) | 66 | 7,920 | 10 | 21,373 | **0** | **0** | 0.11s |
| 2 | `PSL(3, 4).2` on `56` hyperovals of $PG(2, 4)$ | 56 | 40,320 | 14 | 147,257 | **0** | **0** | 0.25s |
| 3 | `AGL(1, 7) wr S_2` ($7 \times 7$) | 49 | 3,528 | 35 | 21,059 | **0** | **0** | 0.05s |
| 4 | `AGammaL(1, 9) wr S_2` ($9 \times 9$) | 81 | 41,472 | 54 | 506,295 | **0** | **0** | 1.69s |
| 5 | `AGammaL(1, 8) wr S_2` ($8 \times 8$) | 64 | 56,448 | 44 | 443,819 | **0** | **0** | 1.04s |
| 6 | `AGL(3, 2) wr S_2` ($8 \times 8$) | 64 | 3,612,672 | 77 | 54,751,144 | **0** | **0** | 1,606.24s |
| 7 | `ASp(4, 3) = 3^4 : Sp(4, 3)` on $\mathbb{F}_3^4$ | 81 | 4,199,040 | 58 | 37,777,719 | **0** | **0** | 130.28s |
| 8 | `PGammaL(2, 8) wr S_2` ($9 \times 9$) | 81 | 4,572,288 | 77 | 57,878,525 | **0** | **0** | 624.56s |
| 9 | **`A_7 wr S_2`** ($7 \times 7$, `2.60e28` 4-tuples!) | 49 | **12,700,800** | 54 | 176,356,891 | **0** | **0** | 5,016.21s |

## Major Algebraic Closure Corollaries (Combined w/ Rounds 1–10)
1. **ALL `4 / 4` Sporadic Mathieu $M_{11}$ Primitive Actions (`11, 12, 55, 66`) = EXACT `0`!** (Combined w/ `M_12(12, 66)`, `M_22(22, 77)`, `M_22.2(22, 77)`, `M_23(23)`: ALL primitive actions of degree $\le 83$ of `4/5` Mathieu groups are `100%` closed!)
2. **100.00% of ALL Non-Alt/Sym Product-Action (`PA`) Primitive Groups of Degree $\le 83$ = EXACT `0`!** (Every primitive wreath product $G \wr S_d$ of degree $\le 83$ is closed — including `S_5 wr S_2`, `S_6 wr S_2`, `A_7 wr S_2`, `AGL(3,2) wr S_2`, `PGammaL(2,8) wr S_2`, `PGL(2,7) wr S_2`, `AGL(2,3) wr S_2`, `AGammaL(1,8/9) wr S_2`, `AGL(1,7) wr S_2`, and all hypercubes `Q_5/Q_6/3^3/3^4/4^3` — leaving ONLY $S_7 \wr S_2$ (`50.8M`), $A_8/S_8 \wr S_2$, and $A_9/S_9 \wr S_2$ in the entire `PA` class!)

## Scope & Revisit Condition
- Model-conditional ONLY on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`).
- Reopen for non-constant/drifting window maps, non-bijective mechanisms, $M_{24}$, $S_7 \wr S_2$, or primitive groups outside these `185+` closed families.
