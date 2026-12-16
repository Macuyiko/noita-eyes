# First-Ever Space-Toggled `2-State` & `3-State` Finite-State Deck Automata (`N1751`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Space-Toggled Finite-State Deck Automaton with state $q \in \{0..M-1\}$ ($M \in \{2, 3\}$):
  - Letter ($p \in [1..26]$): emit $P[p]$; $P \leftarrow P \circ U_{\text{let}}[q]$ (state unchanged within a word).
  - Space ($p = 0$): emit $P[0]$; $P \leftarrow P \circ U_{\text{sp}}[q]$; $q \leftarrow (q + 1) \bmod M$ (Space toggles state).
  - Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `K=27`, `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, exhaustive over all shared initial automaton states $q_0 \in [0..M-1]$ at pos `25`, `cap=200k`.

## Calibration (Recovery Check)
4/4 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 TOG2_COMM q0=1`: `status=1`
- `CALIB2 TOG2_NC q0=0`: `status=1`
- `CALIB3 TOG2_BBINV q0=1`: `status=1`
- `CALIB4 TOG3_COMM q0=2`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `TOG2_LET_COMM_CAT43` (`992` `(s0,s1)` $\times 43$) | 42,656 | 42,656 | **100.00%** | 0 | 0 | 20.7s |
| `TOG2_LET_COMM_NC237` (`6` rels $\times 28s \times 237$) | 39,816 | 39,816 | **100.00%** | 0 | 0 | 17.0s |
| `TOG2_LET_COMM_PRNG10` (`REV/DBL` $\times 10s \times 3,297$) | 65,940 | 65,940 | **100.00%** | 0 | 0 | 41.6s |
| `TOG2_LET_NC_TOP8x7` (`56` pairs $\times 32s$) | 1,792 | 1,792 | **100.00%** | 0 | 0 | 1.0s |
| `TOG2_LET_NC_AFF81` (`81` slopes $\times$ `TOP8` $\times 10s$) | 6,480 | 6,480 | **100.00%** | 0 | 0 | 3.6s |
| `TOG2_FULL_BBINV_280B` (`(B, B^{-1})` $\times 280 \times 32s \times 2$) | 17,920 | 17,920 | **100.00%** | 0 | 0 | 11.5s |
| `TOG2_FULL_TOP8x7` (`(B_0, B_1)` $\times 56 \times 32s \times 2$) | 3,584 | 3,584 | **100.00%** | 0 | 0 | 1.6s |
| `TOG3_8SCH_CAT43` (`M=3`, `8` triples $\times 28s \times 43$) | 9,632 | 9,632 | **100.00%** | 0 | 0 | 5.4s |
| `TOG3_8SCH_NC237` (`M=3`, `8` triples $\times 10s \times 237$) | 18,960 | 18,960 | **100.00%** | 0 | 0 | 15.5s |
| **Grand Total** | **206,780** | **206,780** | **100.0000%** | **0** | **0** | **137.0s** |

## Scope & Limitations
- Excludes all `206,780/206,780 (100.0000%)` tested Space-Toggled `2-State` and `3-State` deck automata (both commuting and non-commuting word-toggled letter moves, plus `(B, B^{-1})` and `TOP8 x TOP7` alternating Space shuffles) under Cluster-1 (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$, state-synchronized isomorphs) with `0` CAP.
- State counts $M \ge 4$, `K!=27`, `no_adj=False`, `PRE-STEP` automata, and arbitrary unstructured `B` remain open.
