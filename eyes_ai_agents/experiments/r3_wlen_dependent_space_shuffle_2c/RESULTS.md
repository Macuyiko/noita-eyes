# First-Ever Word-Length-Dependent Space Shuffle `2-Class` Deck Ciphers (`R^{c*wl} o B`, `B o R^{c*wl}`, `B^{wl}`, Short/Long `T`, & Word-Length-Parity `B`) (`N1755`)

## Coordinates & Corpus
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals. Previously exposed.
- **Model & Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6 + E1 + W1[63:93)`), arbitrary unknown $P_0 \in S_{83}$, `K=27` (Space=0, letters=1..26), `no_adj=True`, `max_wlen=12`, **ZERO `d=0,3,8` pinning**, exhaustive over all shared starting word lengths `wl_0 in [0..12]` at pos `25` with exact per-word-length Space shuffle `U_sp_tbl[wl]` (`cap=200k`):
  - Letter ($p \in [1..26]$): emit $P[p]$; $P \leftarrow P \circ R^s$; $\text{wl} \leftarrow \text{wl} + 1$.
  - Space ($p = 0$): emit $P[0]$; $P \leftarrow P \circ U_{\text{sp}}(\text{wl})$; $\text{wl} \leftarrow 0$.

## Calibration (Recovery Check)
4/4 direct planted arbitrary-$P_0$ calibrations PASSED (`status=1`):
- `CALIB1 ROT_BEF c=+1 FO`: `status=1`
- `CALIB2 ROT_AFT c=-2 M0`: `status=1`
- `CALIB3 POWER B^wl FO`: `status=1`
- `CALIB4 SHORT_LONG T=3`: `status=1`

## Results
| Group | Rules | Exact `NO` | Rate | `SAT` | `CAP` (`UNKNOWN`) | Time |
|---|---:|---:|---:|---:|---:|---:|
| `WLEN_ROTB_CAT43` ($R^{c\cdot\text{wl}} \circ B$, `10c x 32s x 43`) | 13,760 | 13,760 | **100.00%** | 0 | 0 | 9.5s |
| `WLEN_ROTB_NC237` (`10c x 10s x 237`) | 23,700 | 23,700 | **100.00%** | 0 | 0 | 7.1s |
| `WLEN_ROTB_PRNG10` (`c=+-1 x 6s x 3,297`) | 39,564 | 39,564 | **100.00%** | 0 | 0 | 11.3s |
| `WLEN_ROTA_CAT43` ($B \circ R^{c\cdot\text{wl}}$, `10c x 32s x 43`) | 13,760 | 13,760 | **100.00%** | 0 | 0 | 3.9s |
| `WLEN_ROTA_NC237` (`10c x 10s x 237`) | 23,700 | 23,700 | **100.00%** | 0 | 0 | 6.7s |
| `WLEN_ROTA_PRNG10` (`c=+-1 x 6s x 3,297`) | 39,564 | 39,564 | **100.00%** | 0 | 0 | 11.8s |
| `WLEN_POWB_280B_32S` ($B^{\text{wl}}$, `280 B x 32s`) | 8,960 | 8,960 | **100.00%** | 0 | 0 | 2.8s |
| `WLEN_POWB_PRNG10` ($B^{\text{wl}}$, `3,297 B x 10s`) | 32,970 | 32,970 | **100.00%** | 0 | 0 | 10.4s |
| `WLEN_SHLN_TOP8x7_4T` (`T in {2,3,4,5}`, `56 pairs x 32s`) | 7,168 | 7,168 | **100.00%** | 0 | 0 | 6.5s |
| `WLEN_SHLN_280B_BI_SKIP` (`(B,B^{-1})` & `(R^s,B)`, `4T x 280 x 10s`) | 22,400 | 22,400 | **100.00%** | 0 | 0 | 25.9s |
| `WLEN_PARB_TOP8_280BI` (`wl%2` `TOP8x7` + `280` `(B,B^{-1})`) | 10,752 | 10,752 | **100.00%** | 0 | 0 | 13.8s |
| **Grand Total** | **236,298** | **236,298** | **100.0000%** | **0** | **0** | **130.1s** |

## Scope & Limitations
- Excludes all `236,298/236,298 (100.0000%)` tested Word-Length-Dependent Space Shuffle rules under Cluster-1 (`K=27`, `no_adj=True`, `max_wlen=12`, arbitrary $P_0 \in S_{83}$) with `0` CAP.
- Arbitrary unstructured `12`-tuple Space tables, `PRE-STEP` word-length-dependent Space shuffles, `K!=27`, `no_adj=False`, and arbitrary unstructured `B` remain open.
