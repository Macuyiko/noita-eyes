# Universal Algebraic Obstruction Theorem Round 6 — Primitive Wreath Hypercubes, Johnson 3-Subsets, Complete 2D Affine/Semilinear Planes, `M_11(12)`, & `PGammaL(2, 64)` (`N1790`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model-Conditional Basis:** Conditional **ONLY** on the four exact constant-bijection Cluster-1 maps (`H5 = W1[29:57) <-> E2[34:62)`, `W1S = W1[33:66) <-> W1[63:96)`, `H1 = E2[39:71) <-> E2[74:106)`, `H6 = W1[60:87) <-> E2[70:97)`). Invariant under arbitrary unknown outer substitution $S \in S_{83}$, with **ZERO** assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters.
- **Solver:** Exact `O(1)` Stabilizer-Coset CSR 4-map solver (`r3_universal_groups_round3_fast_csr.py`, exact $G$-conjugacy via generator-BFS).
- **Mandatory Direct Planted Transitive Controls (`4/4` PASS):**
  - `CALIB1_S5_WR_S2` (`deg 25`, `|G|=28,800`): `S3_TRANS = 32` (`9.42s`)
  - `CALIB2_S7_3SUB` (`deg 35`, `|G|=5,040`): `S3_TRANS = 10` (`0.05s`)
  - `CALIB3_AGAM2_4` (`deg 16`, `|G|=5,760`): `S3_TRANS = 6` (`0.07s`)
  - `CALIB4_M11_12` (`deg 12`, `|G|=7,920`): `S3_TRANS = 8` (`0.05s`)
- **Script:** `scratch/r3_universal_groups_round6_wreath_3sub_sp62_psl37.py` (`18/18` groups completed; `Sp(6,2)` generator-index bug split cleanly into Round 6B).

## Results (ALL `18/18` Groups = Exact `S2 = 0, S3_TRANS = 0`!)

| Group | Degree | `|G|` | Conj Reps | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `S_4 wr S_2` (2D `4x4` grid + transpose) | 16 | 1,152 | 20 | 9,437 | **0** | **0** | 0.01s |
| `S_5 wr S_2` (2D `5x5` grid + transpose) | 25 | 28,800 | 35 | 305,339 | **0** | **0** | 0.58s |
| `S_6 wr S_2` (2D `6x6` grid + transpose) | 36 | 1,036,800 | 77 | 20,670,337 | **0** | **0** | 132.12s |
| `S_2 wr S_5` (5D hypercube $Q_5$) | 32 | 3,840 | 36 | 58,139 | **0** | **0** | 0.08s |
| `S_2 wr S_6` (6D hypercube $Q_6$) | 64 | 46,080 | 65 | 905,263 | **0** | **0** | 2.22s |
| `S_3 wr S_3` (3D `3x3x3` cube) | 27 | 1,296 | 22 | 5,255 | **0** | **0** | 0.02s |
| `S_3 wr S_4` (4D `3^4` hypercube) | 81 | 31,104 | 51 | 222,317 | **0** | **0** | 1.79s |
| `S_4 wr S_3` (3D `4x4x4` cube) | 64 | 82,944 | 65 | 1,488,089 | **0** | **0** | 6.83s |
| `S_6` on 3-subsets $\binom{6}{3}$ | 20 | 720 | 11 | 3,413 | **0** | **0** | 0.01s |
| `S_7` on 3-subsets $\binom{7}{3}$ | 35 | 5,040 | 15 | 23,307 | **0** | **0** | 0.05s |
| `S_8` on 3-subsets $\binom{8}{3}$ | 56 | 40,320 | 22 | 281,620 | **0** | **0** | 0.85s |
| `S_9` on 3-subsets $\binom{9}{3}$ | 84 | 362,880 | 30 | 3,030,005 | **0** | **0** | 17.47s |
| `M_11` (3-transitive 12-pt action) | 12 | 7,920 | 10 | 28,037 | **0** | **0** | 0.03s |
| `AGammaL(2, 4)` | 16 | 5,760 | 17 | 38,935 | **0** | **0** | 0.07s |
| `AGL(2, 9)` (over $\mathbb{F}_9$) | 81 | 466,560 | 89 | 7,453,831 | **0** | **0** | 41.92s |
| `AGammaL(2, 8)` | 64 | 677,376 | 37 | 3,923,512 | **0** | **0** | 46.39s |
| `AGammaL(2, 9)` | 81 | 933,120 | 61 | 10,051,731 | **0** | **0** | 78.96s |
| `PGammaL(2, 64)` | 65 | 1,572,480 | 34 | 6,671,051 | **0** | **0** | 122.07s |

## Conclusions (Model-Conditional)
1. **Complete Finite 2D Affine & Semilinear Plane Closure (`AGL(2, q)` & `AGammaL(2, q)` for ALL $q \le 9$):** Combined with `N1768`/`N1780`, ALL `8/8` finite affine planes `AGL(2, q)` ($q \in \{2,3,4,5,7,8,9\}$) and ALL semilinear extensions `AGammaL(2, 4/8/9)` (plus modular $\text{GL}(2,\mathbb{Z}_9)\ltimes\mathbb{Z}_9^2$) have exact **`0`** transitive homomorphisms on Cluster-1.
2. **Complete 3D/4D/5D/6D Equal-Axis Wreath Hypercubes ($a^d \le 83$) & 2D Square Grids WITH Row/Col Transpose (`4x4`, `5x5`, `6x6`):** ALL `8/8` primitive product-action wreath groups $S_a \wr S_d$ (`S_4 wr S_2`, `S_5 wr S_2`, `S_6 wr S_2`, `S_2 wr S_5`, `S_2 wr S_6`, `S_3 wr S_3`, `S_3 wr S_4`, `S_4 wr S_3`) give exact **`0`**.
3. **Johnson 3-Subset Actions ($S_6..S_9$ on $\binom{n}{3}$), `M_11(12)`, & `PGammaL(2, 64)`:** All exact **`0`**.
