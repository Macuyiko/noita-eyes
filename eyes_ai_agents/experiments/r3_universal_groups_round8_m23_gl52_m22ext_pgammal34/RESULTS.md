# Universal Algebraic Obstruction Theorem Round 8 — Ten-Million-Element Crown Jewels: Sporadic Mathieu `M_23` (`|G|=10.20M`), 5D Linear `GL(5, 2)` (`|G|=10.00M`), `Aut(M_22) = M_22.2` (`22` & `77`), `M_22(77)`, & `PGammaL(3, 4)` (`N1801`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model-Conditional Basis:** Conditional **ONLY** on the four exact constant-bijection Cluster-1 maps (`H5 = W1[29:57) <-> E2[34:62)`, `W1S = W1[33:66) <-> W1[63:96)`, `H1 = E2[39:71) <-> E2[74:106)`, `H6 = W1[60:87) <-> E2[70:97)`). Invariant under arbitrary unknown outer substitution $S \in S_{83}$, with **ZERO** assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters.
- **Solver:** Exact zero-collision Numba hash-BFS conjugacy finder (`_find_conj_reps_numba`) + 2-edge Stabilizer-Coset CSR 4-map solver (`r3_universal_groups_round8_m23_gl52_m22ext_pgammal34.py`).
- **Mandatory Direct Planted Transitive Controls (`3/3` PASS):**
  - `CALIB1_PGAM3_4` (`deg 21`, `|G|=120,960`): **`S3_TRANS = 8`** (`7.66s`)
  - `CALIB3_M23_TR` (`deg 23`, `|G|=10,200,960`, `17` conj classes): **`S3_TRANS = 14`** (`66.53s`)
  - `CALIB2_GL5_2` (`deg 31`, `|G|=9,999,360`, `27` conj classes): **`S3_TRANS = 15`** (`81.61s`)

## Results (ALL `6/6` Crown-Jewel Groups = Exact `S3_TRANS = 0` in `661.8s`!)

| Group | Degree | `|G|` | Conj Classes | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `PGammaL(3, 4)` on $PG(2, 4)$ | 21 | 120,960 | 20 | 764,693 | **0** | **0** | 1.45s |
| `M_22` on `77` hexads of Witt $S(3,6,22)$ | 77 | 443,520 | 12 | 1,286,979 | **0** | **0** | 11.51s |
| `Aut(M_22) = M_22.2` on `22` pts | 22 | 887,040 | 21 | 5,272,109 | **0** | **0** | 6.29s |
| `Aut(M_22) = M_22.2` on `77` hexads | 77 | 887,040 | 21 | 4,480,584 | **0** | **0** | 14.46s |
| **Sporadic Mathieu `M_23`** (Witt $S(4,7,23)$) | **23** | **10,200,960** | **17** | **44,678,276** | 34 | **0** | **231.34s** |
| **5D Linear `GL(5, 2) = PSL(5, 2)`** ($\mathbb{F}_2^5 \setminus \{0\}$) | **31** | **9,999,360** | **27** | **71,665,209** | **0** | **0** | **233.29s** |

## Conclusions (Model-Conditional)
1. **Four of Five Sporadic Mathieu Groups Universally Closed (`M_11` [11/12/55], `M_12` [12/66], `M_22` [22/77], `M_22.2` [22/77], & `M_23` [23, `|G|=10.20M`]):** Exact **`0`** transitive homomorphisms (`S3_TRANS = 0`) on Cluster-1 across `1.08e28` 4-tuples of `M_23`.
2. **Complete 5D Binary Linear Group `GL(5, 2) = PSL(5, 2)` (`|G| = 9,999,360`):** Exact **`0`** (`S2 = 0, S3_TRANS = 0`) across `1.00e28` 4-tuples on $\mathbb{F}_2^5 \setminus \{0\}$ (and by extension universally excludes every subgroup of `GL(5, 2)` and `PGammaL(3, 4)` under arbitrary outer $S \in S_{83}$).
