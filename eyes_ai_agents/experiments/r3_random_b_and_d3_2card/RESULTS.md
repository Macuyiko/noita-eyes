# N1514: Generic `Uniform(S_83)` Random-$B$ Selectivity Benchmark (`26,000` Rules) and Alignment-Free `D3-2B` 2-Card Block Swap (`13,280` Pairs)

## Model & Scope
- **Corpus:** `data/corpus.json` (1,036 symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, previously exposed). Zero-based, header-inclusive, half-open intervals.
- **Part 1 (`RAND_S83_1000x26`, Selectivity & CAP Benchmark on Generic $S_{83}$):**
  - 1,000 uniformly random permutations $B \sim \text{Uniform}(S_{83})$ (`rng = default_rng(20261201)`) $\times$ all 26 Plain `K=27` strides $s \in [29..54]$ = `26,000` rules evaluated on the Cluster-1 exact 4-map solver (`no_adj=True`, `max_wlen=12`, `cap=150,000`, arbitrary $P_0 \in S_{83}$).
  - Purpose: Empirically measure false-positive (`SAT`) and timeout (`CAP`) rates on unstructured random $B \in S_{83}$ (not a claim of excluding $S_{83}$).
- **Part 2 (`D3-2B`, Alignment-Free $P_0$-Independent 2-Card Block Swap):**
  - At each step, emit $c = P[p]$ ($p \in [0..K-1]$), swap the 2-card pair $(p, (p+1)\bmod 83)$ with $((p+d)\bmod 83, (p+d+1)\bmod 83)$ for $d \in [2..81]$ (disjoint pairs), then rotate by $R^s$ ($s \in [0..82]$).
  - Scope: All $80 \times 83 = 6,640$ $(d, s)$ pairs at `K=27` (Stage 1 exact 1-card forward-backward propagation + singleton elim + 83-matching, plus Stage 2 opening-first MRV-DFS at `cap=150`) and `K=37` (Stage 1) = `13,280` pairs across all 9 panel bodies `[1:]` + corpus prefix/isomorph ties, arbitrary $P_0 \in S_{83}$.
- **Script:** `r3_random_b_and_d3_2card.py` (scratch).

## Planted Calibration
- `D3-2B` planted arbitrary-$P_0$ 9-panel calibration (`d=17, s=35, K=27`): `stage1=2`, `mrv=2` (survives both Stage 1 and Stage 2 MRV-DFS without false refutation).

## Results
| Slice | Scope | Rules / Pairs | Exact NO | SAT | CAP / Surv | Time |
|---|---|---:|---:|---:|---:|---:|
| `RAND_S83_1000x26` | 1,000 random $B \sim \text{Uniform}(S_{83}) \times 26$ Plain `K=27` strides | 26,000 | **26,000 (100.0000%)** | 0 | **0** | 58.8s |
| `D3_2B_K27 Stage1` | $d \in [2..81] \times s \in [0..82]$, `K=27` | 6,640 | 2,904 (43.73%) | — | 3,736 surv | 114.8s |
| `D3_2B_K27 Stage2` | 3,736 Stage-1 survivors, MRV-DFS `cap=150` | 6,640 total | **3,314 (49.91%)** | 0 | 3,326 CAP | 2,321.1s |
| `D3_2B_K37 Stage1` | $d \in [2..81] \times s \in [0..82]$, `K=37` | 6,640 | 753 (11.34%) | — | 5,887 surv | 34.7s |

## Key Takeaway & Limitations
- **Generic $S_{83}$ selectivity:** `0/26,000` false-positive `SAT` and `0/26,000` `CAP` on uniformly random $B \in S_{83}$ confirms `< 3.8e-5` empirical false-positive rate and clean `0% CAP` convergence on unstructured permutations.
- **Exact `D3-2B` exclusions:** `3,314/6,640 (49.91%)` at `K=27` and `753/6,640 (11.34%)` at `K=37` are strictly excluded for arbitrary $P_0 \in S_{83}$.
- **UNKNOWN / Outside scope:** The `3,326` `D3-2B K=27` CAPs and `5,887` `K=37` Stage-1 survivors remain UNKNOWN (2-card moves loosen 1-card propagation); `OMIT_PREV D3-2B` and `ROT_THEN_2B` are outside scope.
