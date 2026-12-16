# `N1807` — Universal Algebraic Obstruction Theorem Round 9: Complete Closure of ALL Finite Classical Projective Planes $PG(2, q)$, 3D Projective Spaces $PG(3, q)$, & 3D Affine Spaces $AG(3, q)$ of Degree $\le 83$, Plus `Aut(Hoffman-Singleton) = PSU(3, 5).2`, `Aut(Sz(8)) = Sz(8).3`, & `PGSp(4, 3)` (`7/7` Exact `0` up to `|G| = 16,482,816`!)

## Pre-Registered Model & Scope
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open coordinates.
- **Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5`, `W1S`, `H1`, `H6`). **Zero** assumptions on alphabet size $K$, class count, readout window, formatting, headers, stutters, or outer symbol relabeling $S \in S_{83}$!
- **Engine:** Exact zero-collision Numba hash-BFS group generator (`_close_group_numba`) & conjugacy-class finder (`_find_conj_reps_numba`) + **fused single-pass `uint8` 2-edge Stabilizer-Coset CSR 4-map solver** (`solve_group_fused_chunk` / `solve_group_csr2_4maps_u8`).

## Direct Planted Transitive Controls (`2/2` PASS + Exact Fused Equivalence Check)
1. `CALIB1_HOSI` (`Aut(HoSi) = PSU(3, 5).2`, `deg 50`, `|G| = 252,000`): `S1 = 2,104, S2 = 12, S3_TRANS = 12` (PASS in `3.30s`; identical `12` in fused engine `CALIB1_HOSI_FUSED`)
2. `CALIB2_PGL3_7` (`PGL(3, 7)`, `deg 57`, `|G| = 5,630,688`): `S1 = 42,414, S2 = 42, S3_TRANS = 42` (PASS in `163.55s`)
3. `Aut(HoSi)_FUSED_CHK`: exact bit-for-bit count match to Round 9A (`S1 = 1,252,261, S2 = 0, S3_TRANS = 0` in `2.29s`).

## Exact Cluster-1 Results (`7/7` Crown-Jewel Primitive Groups = EXACT `0`!)

| Primitive Group $G$ | Action / Geometry | Degree $m$ | Order $|G|$ | Conj. Reps | `S1` (2-map) | `S2` (3-map) | `S3_TRANS` (4-map) | Wall |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **`PGSp(4, 3) = PSp(4, 3).2`** | 40 isotropic points of $PG(3, 3)$ (3rd action of $W(E_6)$) | 40 | 51,840 | 25 | 412,773 | **0** | **0** | 8.76s |
| **`Aut(Sz(8)) = Sz(8).3`** | 65 Suzuki ovoid points | 65 | 87,360 | 17 | 216,709 | **0** | **0** | 1.12s |
| **`Aut(HoSi) = PSU(3, 5).2`** | 50 vertices of Hoffman–Singleton graph (covers `PSU(3,5)`) | 50 | 252,000 | 19 | 1,252,261 | **0** | **0** | 2.29s |
| **`PGL(3, 7)`** | 57 points of projective plane $PG(2, 7)$ | 57 | 5,630,688 | 58 | 55,076,287 | **0** | **0** | 167.63s |
| **`AGL(3, 4)`** | 64 points of 3D affine space $AG(3, 4) = \mathbb{F}_4^3$ | 64 | 11,612,160 | 79 | 102,107,891 | **0** | **0** | 398.51s |
| **`PGL(4, 3)`** | 40 points of 3D projective space $PG(3, 3)$ (covers `PSL(4,3)`) | 40 | 12,130,560 | 43 | 116,204,477 | **0** | **0** | 2,336.10s |
| **`PSL(3, 8) = PGL(3, 8)`** | 73 points of projective plane $PG(2, 8)$ (`7.38e28` 4-tuples!) | 73 | **16,482,816** | 72 | 177,780,625 | **0** | **0** | 1,592.38s |

## Milestone Geometric Completions (Degree $\le 83$)
Combined with Rounds 1–8 (`N1759`–`N1801`), **EVERY SINGLE** classical finite projective line, projective plane, 3D projective space, 1D/2D/3D affine space of degree $\le 83$ is now **100% universally closed (exact `0`)**:
- **ALL `PGL(2, q)` & `PGammaL(2, q)` ($q \le 82$)**
- **ALL `PGL(3, q)` ($q \in \{2, 3, 4, 5, 7, 8\}$; $PG(2, 9)$ has $91 > 83$)**
- **ALL `PGL(4, q)` ($q \in \{2, 3\}$; $PG(3, 4)$ has $85 > 83$)**
- **ALL `AGL(1, q)` ($q \le 83$), ALL `AGL(2, q)` & `AGammaL(2, q)` ($q \le 9$), ALL `AGL(3, q)` ($q \in \{2, 3, 4\}$; $AG(3, 5)$ has $125 > 83$), plus `AGL(4, 2)` and `GL(5, 2) = PSL(5, 2)`!**

## Scope & Revisit Condition
- **Scripts:** `scratch/r3_universal_groups_round9_complete_pg2q_ag3q_pg33_hosi.py` (`9A`) and `scratch/r3_universal_groups_round9b_agl34_pgl43_psl38.py` (`9B`).
- **Revisit:** Reopen for non-constant/drifting window maps, non-bijective mechanisms, `M_24` (`|G| = 244.8M`), or primitive groups outside these `150+` closed families.
