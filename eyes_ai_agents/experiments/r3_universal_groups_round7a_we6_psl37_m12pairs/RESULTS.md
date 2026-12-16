# Universal Algebraic Obstruction Theorem Round 7A — Weyl Group `W(E_6)` (`27` Lines & `36` Double-Sixes), Projective Plane `PSL(3, 7)` (`57` pts), Sporadic `M_11(55)` & `M_12(66)` Pairs, & `PGL(2, q)` Pairs (`N1793`)

## Scope & Setup
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Model-Conditional Basis:** Conditional **ONLY** on the four exact constant-bijection Cluster-1 maps (`H5 = W1[29:57) <-> E2[34:62)`, `W1S = W1[33:66) <-> W1[63:96)`, `H1 = E2[39:71) <-> E2[74:106)`, `H6 = W1[60:87) <-> E2[70:97)`). Invariant under arbitrary unknown outer substitution $S \in S_{83}$, with **ZERO** assumptions on alphabet size $K$, class count, readout window, formatting, headers, or stutters.
- **Solver:** Exact `O(1)` Stabilizer-Coset CSR 4-map solver + fast `uint8` exact conjugacy-BFS engine (`r3_universal_groups_round7_s10_psl37_we6_m12pairs.py`).
- **Mandatory Direct Planted Transitive Controls (`3/3` PASS):**
  - `CALIB1_WE6_27` (`W(E_6)` on `27` lines, `|G|=51,840`, `25` conj classes): **`S3_TRANS = 12`** (`7.32s`)
  - `CALIB2_M12_66` (`M_12` on `66` pairs, `|G|=95,040`, `15` conj classes): **`S3_TRANS = 8`** (`2.38s`)
  - `CALIB3_S10_TR` (`S_10` on `10` pts, `|G|=3,628,800`, `42` conj classes): **`S3_TRANS = 48`** (`14.78s`)
- **Note:** `PGammaL(2, 81)` and `S_10` real runs moved cleanly to Round 7B after registering `GF_EXT[81] = (3, 4, [2, 1, 0, 0])`.

## Results (ALL `9/9` Groups = Exact `S2 = 0, S3_TRANS = 0`!)

| Group | Degree | `|G|` | Conj Classes | `S1` (`W1S+H6`) | `S2` (`+H1`) | `S3_TRANS` (`+H5`) | Wall Time |
|---|---:|---:|---:|---:|---:|---:|---:|
| `W(E_6)` (`O^-(6,2).2`) on `27` lines (Schläfli graph) | 27 | 51,840 | 25 | 356,518 | **0** | **0** | 0.38s |
| `W(E_6)` (`O^-(6,2).2`) on `36` double-sixes | 36 | 51,840 | 25 | 400,985 | **0** | **0** | 0.44s |
| `M_11` on $\binom{11}{2} = 55$ unordered pairs | 55 | 7,920 | 10 | 18,516 | **0** | **0** | 0.17s |
| `M_12` on $\binom{12}{2} = 66$ unordered pairs | 66 | 95,040 | 15 | 341,462 | **0** | **0** | 2.30s |
| `PGL(2, 7)` on $\binom{8}{2} = 28$ unordered pairs | 28 | 336 | 9 | 824 | **0** | **0** | 0.00s |
| `PGL(2, 8)` on $\binom{9}{2} = 36$ unordered pairs | 36 | 504 | 9 | 997 | **0** | **0** | 0.01s |
| `PGL(2, 9)` on $\binom{10}{2} = 45$ unordered pairs | 45 | 720 | 11 | 1,663 | **0** | **0** | 0.01s |
| `PGL(2, 11)` on $\binom{12}{2} = 66$ unordered pairs | 66 | 1,320 | 13 | 3,219 | **0** | **0** | 0.03s |
| **`PSL(3, 7)` on $PG(2, 7)$** | **57** | **1,876,896** | **22** | **7,633,725** | **0** | **0** | **29.28s** |

## Conclusions (Model-Conditional)
All `9/9` primitive groups — including the full Weyl group $W(E_6)$ (`27` lines and `36` double-sixes), projective plane $\text{PSL}(3, 7)$ (`|G| = 1,876,896`, closing projective planes $PG(2, q)$ for all $q \in \{2, 3, 4, 5, 7\}$ alongside `N1768/N1780/N1781`), sporadic Mathieu pair actions `M_11(55)` & `M_12(66)`, and `PGL(2, 7/8/9/11)` pair actions — admit exact **`0`** transitive homomorphisms (`S2 = 0, S3_TRANS = 0`) on Cluster-1.
