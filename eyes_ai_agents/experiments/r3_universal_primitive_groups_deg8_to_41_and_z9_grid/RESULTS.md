# Universal Obstruction Theorem Across 25 Classical, Affine, Projective, & Sporadic Block Groups ($\text{AGL}(2,3) \implies \text{GL}(2,\mathbb{Z}_9)\ltimes\mathbb{Z}_9^2$, $\text{AGL}(3,2)$, $\text{PGL}(3,3)$, $M_{11}$, $\text{AGL}(1,8..41)$, $\text{PGL}(2,7..16)$) (`N1774`)

## 1. Pre-Registration & Scope
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive, previously exposed).
- **Model-Conditional Basis:** Conditional ONLY on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`; 65 active cards, 1 connected component, 96 unique edges, 32 fundamental cycles) — zero assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters!
- **Method:** Exact $G$-conjugacy reduction (conjugacy classes computed explicitly inside $G$, never assuming $S_m$ cycle-type conjugacy!) + exact 3-stage transitive homomorphism search across all 4 Cluster-1 maps (`W1S -> H6 -> H5 -> H1`). Also cross-checked 8 flagship groups on Independent Cluster-2 (`E4-E5-W4`: `H3 + E4E5_MID + E4E5_LATE`).
- **Key Corollary for 9×9 Modular Integer Grids:** Every affine map on the 9×9 modular integer grid $\text{GL}(2, \mathbb{Z}_9) \ltimes \mathbb{Z}_9^2$ (order `314,928`) reduces mod 3 to a map in $\text{AGL}(2, 3)$ (degree `9`, order `432`). Proving `Hom_trans(Cluster-1, AGL(2, 3)) = 0` universally excludes **ALL** 9×9 mod-9 affine grid ciphers (complementing `N1772`'s $\text{AGL}(2, 9) = 0$ on $\mathbb{F}_9^2$!).
- **Script:** `scratch/r3_universal_primitive_groups_deg8_to_41_and_z9_grid.py`.

## 2. Mandatory Direct Planted Transitive Controls (`3/3` PASS)
| Control | Group | Degree | `|G|` | Exact $G$-Reps | Recovered (`s3_trans`) |
|---|---|---:|---:|---:|---:|
| `CALIB1_AGL23_TRANS` | $\text{AGL}(2, 3)$ | 9 | 432 | 11 | `6` (**PASS**) |
| `CALIB2_PGL2_11_TR` | $\text{PGL}(2, 11)$ | 12 | 1,320 | 13 | `11` (**PASS**) |
| `CALIB3_M11_TRANS` | $M_{11}$ (Mathieu) | 11 | 7,920 | 10 | `6` (**PASS**) |

## 3. Exact Results — ALL `25 / 25` Groups = Exact `0` on Cluster-1 (`50.5s` Total!)
| Group | Degree | `|G|` | $G$-Reps | Stage 1 (`W1S+H6`) | Stage 2 (`+H5`) | **Stage 3 Transitive** | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| **$\text{AGL}(2, 3)$** ($\implies \text{GL}(2,\mathbb{Z}_9)\ltimes\mathbb{Z}_9^2$!) | 9 | 432 | 11 | 1,477 | 0 | **`0`** | 0.06s |
| **$\text{AGL}(3, 2)$** (3D binary cube) | 8 | 1,344 | 11 | 5,971 | 7 | **`0`** | 0.54s |
| **$\text{PGL}(3, 3)$** ($\text{PG}(2,3)$, `13x6=78`) | 13 | 5,616 | 12 | 27,375 | 16 | **`0`** | 15.56s |
| **$M_{11}$** (Sporadic Mathieu, `11x7=77`) | 11 | 7,920 | 10 | 26,702 | 62 | **`0`** | 17.74s |
| **ALL 15 $\text{AGL}(1, q)$** ($q \in \{8,9,11,13,16,17,19,23,25,27,29,31,32,37,41\}$) | 8..41 | 56..1,640 | 8..41 | 63..8,079 | **0 (all 15!)** | **`0` (all 15!)** | 7.98s |
| **ALL 6 $\text{PGL}(2, q)$** ($q \in \{7,8,9,11,13,16\}$) | 8..17 | 336..4,080 | 9..17 | 1,148..12,804 | **0 (all 6!)** | **`0` (all 6!)** | 9.89s |

- **Independent Cluster-2 (`E4-E5-W4`, 3 maps alone):** `PGL(2, 8) = 0` (`0.17s`) and `PGL(2, 9) = 0` (`0.42s`) independently on `E4-E5-W4` alone! (Other 6 groups admit `6..150` 3-map homs on Cluster-2 alone, all excluded by Cluster-1.)

## 4. Scope Boundary
Combined with `N1759`, `N1760`, `N1762`, `N1764`, and `N1772`, NO exact constant-bijection Cluster-1 realization exists inside:
- **Any 1D affine group** $\text{AGL}(1, q)$ (pointwise $q \in \{37..83\}$ or block-system $q \in \{8..41\}$),
- **Any 2D 9×9 affine grid** — NEITHER finite-field $\text{AGL}(2, 9)$ on $\mathbb{F}_9^2$ NOR modular-integer $\text{GL}(2, \mathbb{Z}_9) \ltimes \mathbb{Z}_9^2$,
- **Any projective line** $\text{PGL}(2, q)$ (pointwise $q \in \{64..83\}$ or block-system $q \in \{7..16\}$),
- **Any Abelian, Dihedral $D_m$ ($m \ge 2$), $S_2..S_7$, $\text{AGL}(3,2)$, $\text{PGL}(3,3)$, or Mathieu $M_{11}$ block system**!
Reopen for non-constant/drifting window maps, non-bijective mechanisms, or wreath actions over larger simple groups outside this list.
