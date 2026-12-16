# N1511: 1-Swap-Perturbed Letter Step (`U_0 = R^s o swap(0, j)` / `swap(0, j) o R^s`) + Space Shuffle `B` (43,056 Arbitrary-`P_0` Rules)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Mechanism:** 2-Class XGAK with arbitrary unknown starting deck $P_0 \in S_{83}$ where every ordinary letter ($p \in [1..26]$) performs a **1-swap-perturbed cyclic rotation** $U_0 = R^s \circ \operatorname{swap}(0, j)$ (or $\operatorname{swap}(0, j) \circ R^s$, creating non-cyclic / 2-cycle-split orbits unlike pure $R^s$), and space ($p = 0$) performs $U_1 = B$ (either a pure cyclic cut $R^c$ or a catalog shuffle).
- **Solver:** Cluster-1 exact 4-map solver (`H5 + W1S + H1 + H6` + `W1[63:93)` replay, Plain `K=27`, `no_adj=True`, `max_wlen=12`, `cap=150,000`, arbitrary $P_0 \in S_{83}$).
- **Script:** `r3_naugam_u0_plus_space_b.py` (scratch).

## Planted Calibrations (Arbitrary Random $P_0 \in S_{83}$)
Both planted arbitrary-$P_0$ calibrations with $U_0 = R^{35} \circ \operatorname{swap}(0, 1)$ passed before the sweep:
- `NAUG_U0_R1` ($U_1 = R^1$): `status=1` (EXACT SAT)
- `NAUG_U0_M0` ($U_1 = \text{MONGEAN\_0}$): `status=1` (EXACT SAT)

## Results (60.5s wall time)
| Slice | Scope | Rules | Exact NO | SAT | CAP | Time |
|---|---|---:|---:|---:|---:|---:|
| `NAUGAM_U0_RC_8CUTS` | $U_0 = R^s \circ \operatorname{swap}(0,j)$ ($j \in [1..82], s \in [29..54]$) $\times$ 8 cuts $R^c$ ($c \in \{0,1,2,82,2s,-s,41,42\}$) | 17,056 | 17,056 (100.0000%) | 0 | 0 | 28.1s |
| `NAUGAM_U0_TOP8_B` | $U_0 = R^s \circ \operatorname{swap}(0,j)$ ($j \in [1..82], s \in [29..54]$) $\times$ TOP8 catalog $B$ | 17,056 | 17,056 (100.0000%) | 0 | 0 | 20.1s |
| `NAUGAM_SWAPF_43B` | $U_0 = \operatorname{swap}(0,j) \circ R^s$ ($j \in \{1,2,3,26,27,41,42,82\}, s \in [29..54]$) $\times$ all 43 catalog $B$ | 8,944 | 8,944 (100.0000%) | 0 | 0 | 12.2s |
| **TOTAL** | **All 3 slices** | **43,056** | **43,056 (100.0000%)** | **0** | **0** | **60.5s** |

## Exact Exclusion Scope & Limitations
- **Excluded (0 CAP, arbitrary $P_0 \in S_{83}$):** All 43,056 tested $(U_0, U_1)$ pairs under Plain `K=27`, `no_adj=True`, `max_wlen=12`, $s \in [29..54]$.
- **Outside scope:** Strides $s \notin [29..54]$, non-zero-anchored swaps $\operatorname{swap}(a,b)$ with $a,b > 0$, `OMIT_PREV`, `no_adj=False`, `K > 27`, non-catalog $U_1$, and $>2$ classes.
