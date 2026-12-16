# First-Ever Word-Position-Modular (`wl % 2`, Non-Commuting `wl % 2`, `wl % 3`) & Word-Initial (`wl == 0`) `2-Class` Deck Ciphers (`N1752`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `K=27` (Space=0, letters=1..26), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, exhaustive over all shared starting word lengths `wl_0 in [0..12]` at pos `25` with exact `sync_mode` equivalence (explicitly allowing mismatched word lengths of equal parity/mod-3/word-initial class to enter `H5`/`W1S`/`H6`, `cap=200k`):
  1. **Word-Position Parity (`wl % 2`, commuting & non-commuting):** Even letter positions in a word apply $U_0$, odd positions apply $U_1$, Space applies $B$ and resets `wl = 0`.
  2. **Word-Position Mod-3 (`wl % 3`):** Letter positions apply $(R^{s_0}, R^{s_1}, R^{s_2})$ cyclically within each word, Space resets `wl = 0`.
  3. **Word-Initial (`wl == 0` vs `wl > 0`, commuting & non-commuting):** First letter of every word applies special move $U_{\text{init}}$, internal letters apply $R^{s_0}$, Space applies $B_{\text{sp}}$.

## Calibration (Recovery Check)
4/4 direct planted arbitrary-$P_0$ calibrations (explicitly planting mismatched word lengths `wl_W=7 != wl_E` entering non-space `H5[0]`) PASSED (`status=1`):
- `CALIB1 WPAR_COMM 28,55`: `status=1`
- `CALIB2 WPAR_NC R31,M0`: `status=1`
- `CALIB3 WMOD3 28,35,48`: `status=1`
- `CALIB4 WINIT_NC M0,R31`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `WPAR_COMM_992_CAT43` (`992` `(s0,s1)` $\times 43$) | 42,656 | 42,656 | **100.00%** | 0 | 0 | 136.4s |
| `WPAR_COMM_6REL_NC237` (`6` rels $\times 28s \times 237$) | 39,816 | 39,816 | **100.00%** | 0 | 0 | 145.8s |
| `WPAR_COMM_PRNG10` (`REV/DBL` $\times 10s \times 3,297$) | 65,940 | 65,940 | **100.00%** | 0 | 0 | 247.8s |
| `WPAR_NC_TOP8x7_32S` (`56` pairs $\times 32s$) | 1,792 | 1,792 | **100.00%** | 0 | 0 | 5.9s |
| `WPAR_NC_AFF81_TOP8` (`81` slopes $\times$ `TOP8` $\times 10s$) | 6,480 | 6,480 | **100.00%** | 0 | 0 | 19.5s |
| `WMOD3_8SCH_CAT43` (`8` triples $\times 28s \times 43$) | 9,632 | 9,632 | **100.00%** | 0 | 0 | 22.9s |
| `WMOD3_8SCH_NC237` (`8` triples $\times 10s \times 237$) | 18,960 | 18,960 | **100.00%** | 0 | 0 | 39.3s |
| `WINIT_COMM_992_TOP8` (`992` pairs $\times$ `TOP8`) | 7,936 | 7,936 | **100.00%** | 0 | 0 | 12.9s |
| `WINIT_COMM_6REL_CAT43` (`6` rels $\times 28s \times 43$) | 7,224 | 7,224 | **100.00%** | 0 | 0 | 14.8s |
| `WINIT_NC_TOP8x8_32S` (`64` pairs $\times 32s$) | 2,048 | 2,048 | **100.00%** | 0 | 0 | 4.4s |
| **Grand Total** | **202,484** | **202,484** | **100.0000%** | **0** | **0** | **668.7s** |

## Scope & Limitations
- Excludes all `202,484/202,484 (100.0000%)` tested Word-Position-Parity (`wl % 2`, commuting & non-commuting), Word-Position Mod-3 (`wl % 3`), and Word-Initial (`wl == 0`, commuting & non-commuting) rules under Cluster-1 (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$) with `0` CAP.
- Period $\ge 4$ word-position schedules, `K!=27`, `no_adj=False`, `PRE-STEP`, and arbitrary unstructured `B` remain open.
