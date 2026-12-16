# Universal Algebraic Obstruction Extensions: Trimmed-Core Cluster-1 Robustness, Independent Cluster-2 (`E4-E5-W4`), $S_6$/$S_7$ Block Systems, & 2D-Affine $\text{AGL}(2, 9)$ (`N1772`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Model-Conditional Basis:** Conditional ONLY on exact constant-bijection windows (zero assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters!).
  - **Cluster-1 (`W1`/`E2`, 4 maps):** `H5 = W1[29:57)<->E2[34:62)`, `W1S = W1[33:66)<->W1[63:96)`, `H1 = E2[39:71)<->E2[74:106)`, `H6 = W1[60:87)<->E2[70:97)`.
  - **Independent Cluster-2 (`E4`/`E5`/`W4`, 3 maps, ZERO `W1`/`E2` data!):** `H3 = E4[68:102)<->W4[71:105)`, `E4E5_MID = E4[57:90)<->E5[58:91)`, `E4E5_LATE = E4[68:98)<->E5[69:99)`.
- **Scripts:** `scratch/r3_universal_trimmed_core_cluster2_and_s6_s7_agl29.py` & `scratch/r3_finish_agl29_4map_and_pgl2_c2_trim3.py`.

## 2. Mandatory Direct Planted Controls (`7/7` PASS)
| Control | Target Group / Structure | Recovered |
|---|---|---:|
| `CALIB1_TRIM4_AGL83` | Planted $\text{AGL}(1, 83)^4$ on `(4,4)`-trimmed lengths | `pair=1, full=1` (**PASS**) |
| `CALIB2_S6_TRANSITIVE` | Planted transitive $S_6$ 6-block coloring on Cluster-1 density | `s3_trans=6` (**PASS**) |
| `CALIB3_S7_TRANSITIVE` | Planted transitive $S_7$ 7-block coloring on Cluster-1 density | `s3_trans=7` (**PASS**) |
| `CALIB4_AGL29_NONCOLL` | Planted non-collinear $\text{AGL}(2, 9)^2$ | `sols=2` (**PASS**) |
| `CALIB5_AGL29_COLLIN` | Planted strictly-collinear scalar-homothety $\text{AGL}(2, 9)^2$ | `sols=970` (**PASS**) |
| `CALIB6_AGL29_4MAP` | Planted 4-map $\text{AGL}(2, 9)^4$ on $\mathbb{F}_9^2$ | `pair=2, +m2=2, +m3=2` (**PASS**) |
| `CALIB7_PGL2_83_4MAP` | Planted 4-map $\text{PGL}(2, 83)^4$ on $\mathbb{P}^1(\mathbb{F}_{83})$ | `pair=1, +m2=1, +m3=1` (**PASS**) |

## 3. Exact Results

### Part 1 — Trimmed-Core Cluster-1 Robustness (Closing Boundary-Extension Caveat of `N1759`/`N1760`)
| Trim `(L, R)` | Active `V` | Comps | Unique `E` | Cycles | Integer `SNF` | Dihedral $D_m$ | $\text{AGL}(1, 83)^4$ |
|---|---:|---:|---:|---:|---|---:|---|
| `TRIM(0,0)` (full) | 65 | 1 | 96 | 32 | `[1, 1, 1, 1]` | `0 / 16` | `pair=0, full=0` |
| `TRIM(1,1)` (`-1` both ends) | 65 | 3 | 89 | 27 | `[1, 1, 1, 1]` | `0 / 16` | `pair=244, full=0` |
| `TRIM(2,2)` (`-2` both ends) | 64 | 4 | 83 | 23 | `[1, 1, 1, 1]` | `0 / 16` | `pair=623, full=0` |
| `TRIM(1,0)` / `(2,0)` / `(3,0)` | 65 / 64 / 63 | 2 | 93 / 91 / 88 | 30 / 29 / 27 | `[1, 1, 1, 1]` | `0 / 16` | `pair=0, full=0` |
| `TRIM(0,1)` / `(0,2)` | 65 / 65 | 2 / 3 | 92 / 88 | 29 / 26 | `[1, 1, 1, 1]` | `0 / 16` | `pair=82/235, full=0` |

Even after trimming **2 symbols from BOTH ends of all 4 Cluster-1 windows** (`-13` edges) or **3 symbols from the left**, `SNF = [1,1,1,1]`, `Dihedral = 0/16`, and **`AGL(1, 83)^4 = 0`** remain invariant!

### Part 2 — Independent Cluster-2 (`E4-E5-W4`) & Joint Cluster-1 + Cluster-2 Audit
| Cluster | Active `V` | Unique `E` | Cycles | `SNF` | Dihedral | $\text{AGL}(1, 83)$ | $\text{PGL}(2, 83)$ | $\text{AGL}(2, 9)$ |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| **Cluster-2 (`H3+MID+LATE`, NO `W1/E2`!)** | 62 | 82 | 24 | `[1, 1, 1]` | `0 / 8` | **`0`** | **`0`** (`36,436 -> 0`) | **`0`** (`103,664 -> 0`) |
| **Joint `C1 + C2` (6-map)** | 77 (`75` giant) | 153 | 78 | `[1,1,1,1,1,1]` | `0 / 64` | **`0`** | — | — |

Every universal obstruction theorem (`SNF`/Abelian, Dihedral $D_m$, $\text{AGL}(1, 83)$, $\text{PGL}(2, 83)$, and $\text{AGL}(2, 9)$) holds **independently on Cluster-2 (`E4-E5-W4`)** with ZERO `W1`/`E2` data!

### Part 3 — Universal $S_6$ & $S_7$ Transitive Block-System Theorem on Cluster-1
| Group | `|G|` | Conj Reps | 4-Tuple Space / Conj | Stage 1 (`W1S+H6`) | Stage 2 (`+H5`) | **Stage 3 Full Transitive** | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| **$S_6$** | 720 | 11 | `4,105,728,000` | 3,490 | 6 | **`0`** | 0.3s |
| **$S_7$** | 5,040 | 15 | `1,920,360,960,000` | 34,492 | 291 | **`0`** | 16.3s |

Combined with `N1760`, **ZERO** transitive block systems exist in **$S_2, S_3, S_4, S_5, S_6, S_7$** (all $m \in \{2..7\}$, including non-solvable $A_5, A_6, A_7, \text{PSL}(2,7), \text{PSL}(2,9), \text{PGL}(2,5), \text{AGL}(1,7)$)!

### Part 4 — Universal 2D-Affine $\text{AGL}(2, 9)$ ($\mathbb{F}_9^2$, 81 pts, order `466,560`, `4.74 x 10^{22}` 4-tuples) Impossibility Theorem
- **Cluster-1 (`W1S+H6+H5+H1`):** All `576` canonical `g_W1S` × all `466,560` `g_H6` (`268.7M` canonical pairs covering `2.17 x 10^{11}` pairs) -> `5,034` `W1S+H6` pairs -> `14` consistent with `H1` internal edges -> **EXACT `0`** consistent with all `65` vertices and `96` edges (with all collinear completions exhaustively checked over all `5,760` $\text{GL}(2,9)$ matrices!).
- **Cluster-2 (`H3+MID+LATE`):** `103,664` `H3+MID` pairs -> **EXACT `0`** consistent with `LATE`!

## 4. Scope Boundary
Conditional solely on exact constant-bijection Cluster-1 / Cluster-2 maps (or trimmed cores through `TRIM(2,2)` / `TRIM(3,0)`). Reopen for non-constant / drifting window maps, non-bijective / stateful-readout mechanisms, or higher-rank groups not contained in $\text{AGL}(1,q)$, $\text{PGL}(2,q)$, $\text{AGL}(2,9)$, or $S_2..S_7$ block wreaths.
