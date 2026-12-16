# Experiment `r3_universal_groups_round5_onan_scott_and_c2` (`N1785`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model-Conditional Basis:**
  - **Part A (Cluster-1):** Conditional ONLY on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`).
  - **Part B (Independent Cluster-2):** Conditional ONLY on exact constant-bijection Cluster-2 maps (`H3 = E4[68:102)<->W4[71:105)`, `E4E5_MID = E4[57:90)<->E5[58:91)`, `E4E5_LATE = E4[68:98)<->E5[69:99)`) — **ZERO `W1/E2` data!**
  - **Zero** assumptions on `K`, class count, readout window, formatting, headers, stutters, or arbitrary outer 83-symbol substitutions $S \in S_{83}$.
- **Algorithm:** Exact `O(1)` Stabilizer-Coset CSR Homomorphism Solver (4-map on Cluster-1; 3-map on Cluster-2 using the `16` internal `LATE` edges inside the `42`-vertex giant component of `H3 + MID`).
- **Mandatory Direct Planted Transitive Controls (`4/4` PASS):**
  - `CALIB1_C1_PSU34` (`deg=65, |G|=62,400`): `S3_TRANS=64` (`7.71s`) PASS
  - `CALIB2_C1_S7_PRS` (`S_7` on `21` pairs, `|G|=5,040`): `S3_TRANS=10` (`0.03s`) PASS
  - `CALIB3_C2_M12_TR` (Cluster-2 3-map CSR `M_12`): `S2_TRANS=8` (`3.41s`) PASS
  - `CALIB4_C2_S8_TR` (Cluster-2 3-map CSR `S_8`): `S2_TRANS=12` (`0.12s`) PASS

## Part A — All `14 / 14` Brand-New Cluster-1 O'Nan–Scott Primitive Groups = Exact `0`!
| Group | Deg | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PGL(2, 67)` [block] | 68 | 300,696 | 69 | 1,332,157 | 0 | **0** | 10.97s |
| `PGL(2, 71)` [block] | 72 | 357,840 | 73 | 1,570,088 | 0 | **0** | 13.45s |
| `PGL(2, 73)` [block] | 74 | 388,944 | 75 | 1,703,520 | 0 | **0** | 16.92s |
| `PGL(2, 79)` [block] | 80 | 492,960 | 81 | 2,189,008 | 0 | **0** | 23.71s |
| `PGL(2, 81)` [block] | 82 | 531,360 | 83 | 2,292,448 | 0 | **0** | 34.77s |
| `PGL(2, 83)` [block] | 84 | 571,704 | 85 | 2,540,045 | 0 | **0** | 30.58s |
| `PSU(4, 2)` [45 isotropic pts] | 45 | 25,920 | 20 | 183,703 | 0 | **0** | 0.53s |
| `PSU(3, 4)` [65 isotropic pts] | 65 | 62,400 | 22 | 270,954 | 0 | **0** | 1.66s |
| `A_5` regular | 60 | 60 | 5 | 63 | 0 | **0** | 0.00s |
| `S_5` on unordered pairs $\binom{5}{2}$ | 10 | 120 | 7 | 340 | 0 | **0** | 0.00s |
| `S_6` on unordered pairs $\binom{6}{2}$ | 15 | 720 | 11 | 2,930 | 0 | **0** | 0.00s |
| `S_7` on unordered pairs $\binom{7}{2}$ | 21 | 5,040 | 15 | 26,529 | 0 | **0** | 0.04s |
| `S_8` on unordered pairs $\binom{8}{2}$ | 28 | 40,320 | 22 | 316,347 | 0 | **0** | 0.42s |
| `S_9` on unordered pairs $\binom{9}{2}$ | 36 | 362,880 | 30 | 3,699,631 | 0 | **0** | 7.21s |

## Part B — Independent Cluster-2 (`E4-E5-W4`, Zero `W1/E2` Data) Cross-Audit (`20` Groups)
- **Independently `0` on Cluster-2 alone:** **`S_5` (`0.00s`)** and **Suzuki `Sz(8)` (`1.22s`)** (in addition to `N1772/N1774`'s `Abelian, Dihedral, AGL(1,83), PGL(2,83), AGL(2,9), PGL(2,8), PGL(2,9) = 0`).
- **Non-zero on 3-map Cluster-2 alone (all killed to `0` by 4-map Cluster-1):**
  `S_6 (30), S_7 (172), S_8 (2,028), AGL(2,3) (18), AGL(2,4) (18), AGL(2,5) (332), AGL(2,7) (786), AGL(2,8) (4,032), AGL(3,2) (12), PGL(3,3) (147), PGL(3,4) (1,302), PGL(4,2) (427), M_11 (196), M_12 (3,529), PSU(3,3) (110), PSU(4,2) (144), PSU(3,4) (240), PSp(4,3) (498)`.

## Interpretation & Limits
- **Complete `PGL(2, q)` Block-System + Pointwise Closure (`33/33`):** Every `PGL(2, q)` for all `33` prime powers `2 <= q <= 83` is now universally excluded on Cluster-1 BOTH pointwise AND as an arbitrary non-injective block-system quotient!
- Across `N1759..N1785`, **`100+` classical, affine, projective, semilinear, unitary, symplectic, Suzuki, sporadic Mathieu, & symmetric groups** are now proven exact `0` on Cluster-1 (with `S_5` and `Sz(8)` also independently proven `0` on Cluster-2).
- **Script:** `scratch/r3_universal_groups_round5_onan_scott_and_c2.py`.
