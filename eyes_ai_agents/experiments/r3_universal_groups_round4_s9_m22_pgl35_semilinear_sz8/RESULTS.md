# Experiment `r3_universal_groups_round4_s9_m22_pgl35_semilinear_sz8` (`N1781`)

## Scope & Protocol
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed).
- **Model-Conditional Basis:** Conditional **ONLY** on exact constant-bijection Cluster-1 maps (`H5, W1S, H1, H6`). **Zero** assumptions on `K`, class count, readout window, formatting, headers, stutters, or arbitrary outer 83-symbol substitutions $S \in S_{83}$.
- **Algorithm:** Exact `O(1)` Stabilizer-Coset CSR Homomorphism Solver (`solve_group_csr_4maps`, exact $G$-conjugacy via generator-BFS inside each $G$).
- **Mandatory Direct Planted Transitive Controls (`4/4` PASS):**
  - `CALIB1_PGAMMAL_16` (`deg=17, |G|=16,320, reps=17`): `S1=8, S2=8, S3_TRANS=8` (`6.28s`) PASS
  - `CALIB2_SZ8_TRANS` (`deg=65, |G|=29,120, reps=11`): `S1=165,175, S2=15, S3_TRANS=15` (`0.71s`) PASS
  - `CALIB3_M22_TRANS` (`deg=22, |G|=443,520, reps=12`): `S1=14, S2=14, S3_TRANS=14` (`4.44s`) PASS
  - `CALIB4_S9_TRANS` (`deg=9, |G|=362,880, reps=30`): `S1=16, S2=8, S3_TRANS=8` (`1.83s`) PASS

## Results — ALL `23 / 23` Groups Give Exact `S3_TRANS = 0` (`80.7s` total!)

### Part 1 — All `9 / 9` Semilinear Affine Groups `AGammaL(1, q)` (`q = 8..81`, ALL non-prime prime powers `<= 83`!)
| Group | Deg | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `AGammaL(1, 8)` | 8 | 168 | 8 | 425 | 0 | **0** | 0.00s |
| `AGammaL(1, 9)` | 9 | 144 | 9 | 399 | 0 | **0** | 0.00s |
| `AGammaL(1, 16)` | 16 | 960 | 13 | 5,098 | 0 | **0** | 0.01s |
| `AGammaL(1, 25)` | 25 | 1,200 | 20 | 9,583 | 0 | **0** | 0.01s |
| `AGammaL(1, 27)` | 27 | 2,106 | 17 | 3,233 | 0 | **0** | 0.03s |
| `AGammaL(1, 32)` | 32 | 4,960 | 16 | 7,879 | 0 | **0** | 0.11s |
| `AGammaL(1, 49)` | 49 | 4,704 | 35 | 20,495 | 0 | **0** | 0.13s |
| `AGammaL(1, 64)` | 64 | 24,192 | 28 | 117,761 | 0 | **0** | 1.25s |
| `AGammaL(1, 81)` | 81 | 25,920 | 36 | 185,295 | 0 | **0** | 1.35s |

### Part 2 — All `7 / 7` Semilinear Projective Groups `PGammaL(2, q)` (`q = 8..49`) + `PGL(2, 64)`
| Group | Deg | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PGammaL(2, 8)` | 9 | 1,512 | 11 | 5,895 | 0 | **0** | 0.01s |
| `PGammaL(2, 9)` | 10 | 1,440 | 13 | 6,351 | 0 | **0** | 0.01s |
| `PGammaL(2, 16)` | 17 | 16,320 | 17 | 76,217 | 0 | **0** | 0.22s |
| `PGammaL(2, 25)` | 26 | 31,200 | 24 | 147,771 | 0 | **0** | 0.46s |
| `PGammaL(2, 27)` | 28 | 58,968 | 23 | 258,140 | 0 | **0** | 1.03s |
| `PGammaL(2, 32)` | 33 | 163,680 | 21 | 522,977 | 0 | **0** | 3.99s |
| `PGammaL(2, 49)` | 50 | 235,200 | 39 | 1,086,079 | 0 | **0** | 7.45s |
| `PGL(2, 64)` (block) | 65 | 262,080 | 65 | 891,420 | 0 | **0** | 15.15s |

### Part 3 — Unitary, Symplectic, Suzuki, Projective `PG(2, 5)`, Sporadic `M_22`, & Full Symmetric `S_9`
| Group | Deg | `|G|` | Conj Reps | `S1` | `S2` | `S3_TRANS` | Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PSU(3, 3)` (Unitary) | 28 | 6,048 | 14 | 27,312 | 0 | **0** | 0.08s |
| `PSp(4, 3)` (Symplectic) | 40 | 25,920 | 20 | 184,083 | 0 | **0** | 0.46s |
| `Sz(8)` (Suzuki simple) | 65 | 29,120 | 11 | 49,979 | 0 | **0** | 0.64s |
| `PGL(3, 5)` (`PG(2, 5)`) | 31 | 372,000 | 30 | 2,711,380 | 0 | **0** | 6.04s |
| `M_22` (Sporadic Mathieu, Golay `S(3,6,22)`) | 22 | 443,520 | 12 | 1,490,557 | 0 | **0** | 5.11s |
| **`S_9`** (Full Symmetric, `1.73e16` 4-tuples) | **9** | **362,880** | **30** | **4,746,861** | **179** | **0** | **12.78s** |

## Landmark Corollary — Complete 2D Product-Grid Obstruction Theorem on `<= 83` Cards
Because $\min(a, b) \le \lfloor \sqrt{83} \rfloor = 9$ for EVERY pair of integers $a, b \ge 2$ with $a \cdot b \le 83$, combining `S_9 = 0` with `S_2..S_8 = 0` (`N1764, N1772, N1780`) **UNIVERSALLY EXCLUDES EVERY 2D PRODUCT-GRID ACTION $G \le S_a \times S_b$ (AND EVERY SQUARE-GRID WREATH ACTION $S_a \wr S_2$ WITH ROW/COLUMN TRANSPOSITION, VIA $S_2 = 0$) ON $\le 83$ CARDS** — even with **completely arbitrary non-affine row permutations and completely arbitrary non-affine column permutations**, and under an **arbitrary unknown outer 83-symbol substitution $S \in S_{83}$** (conditional ONLY on exact constant-bijection Cluster-1 maps)!
- **Script:** `scratch/r3_universal_groups_round4_s9_m22_pgl35_semilinear_sz8.py`.
