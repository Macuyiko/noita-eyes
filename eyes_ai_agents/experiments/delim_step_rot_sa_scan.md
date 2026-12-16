# N2294 — Complete Weak-Policy Investigation of Delimiter-Stepping / Word-Boundary Rotation Ciphers (`82+1` & Raw-83, Zipfian-IC + Entropy-MLE + Exact `S1 in {0, 41}` Exclusion)

## 1. Model, Symmetry & Exact Deductive Exclusions

This experiment tests physically natural **delimiter-stepping / word-boundary rotation ciphers** (where the wheel stays stationary inside words and turns by $S_1$ only when a designated delimiter character $p^*$ — such as space, punctuation, or any single trigger symbol — is emitted):
- **`82+1` Hidden-Card (`H82`):** Emit `c = deck[p]`; `swap(deck[p], deck[82])`; if `p == p*`: `rot(deck[:82], S1)`.
- **Raw-83 (`R83`):** Emit `c = deck[p]`; if `p == p*`: `rot(deck[:83], S1)`.

### Exact Symmetry & Deductive Reduction (All `82 + 83 = 165` Strides $S_1$)
1. **Trigger Gauge:** Rotational renumbering ($p \mapsto p - p^* \bmod M$) fixes $p^* = 0$ without loss of generality.
2. **Exact Dual-Certified Deductive Exclusions (ANY $K \le 82/83$):**
   - $S_1 = 0$ (both `H82` and `R83`): pure monoalphabetic substitution; the 20-token weak-tie component forces 20 distinct symbols equal (impossible).
   - `H82` $S_1 = 41$: $\text{rot} \in \{0, 41\} \implies \text{pos}[T] \equiv p \pmod{41}$ everywhere, forcing all 20 tokens of the largest weak-tie component onto one residue mod 41 — impossible since $\mathbb{Z}_{82} \to \mathbb{Z}_{41}$ is strictly 2-to-1 (`EXCL_FIB3`, verified dual cert on tokens `[0, 2, 6]`).
3. **Complete Unit-Scaling Reduction (`162/162` remaining strides covered):**
   - $\mathbb{Z}_{82}^*$ (`40` units) collapses all `80` surviving `H82` strides into **`H82 S1 = 1`** (`40` odd strides) and **`H82 S1 = 2`** (`40` even strides).
   - $\mathbb{Z}_{83}^*$ (`82` units) collapses all `82` nonzero `R83` strides into **`R83 S1 = 1`**.

## 2. Protocol, Controls & Verification

- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells; `1,018` peeled `82+1` tokens `raw[2, end)`), strictly the **60 weak ties** only, common `raw 1` reset, NO language/layout/class-size assumptions.
- **Script:** [delim_step_rot_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/delim_step_rot_sa_scan.py) (SHA-256 `9bad4ed7e598e60f8ec6a8f1b73abab5059371652d1b2e199e1950c9e0433a92`), `893.73s` runtime (`5.760B` target evals). Exact true-key roundtrip (`bt = 0`) and independent re-evaluation + bijection assertions passed on every reported endpoint.
- **Objectives:** Zipfian-IC ($E_{\text{IC}} = 5\,\text{bt} + 1.5\,K - 0.022\,\text{sq}$, $T_0 = 25 \to 0.20$) and Shannon-Entropy MLE ($E_{\text{MLE}} = 4\,\text{bt} - 2\sum c\ln c + 2\,K$, $T_0 = 50 \to 0.20$).

### Controls (`48 x 6M = 288M` Evals Each — Half of Target Per-Restart Budget)

| Control | Arch | $K$ | Trigger Rank | $\alpha$ | Objective | True $E$ | Best $E$ | `bt` | `K` | `sq` |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|---:|
| `IC_H82_SPACE_K41_S1` | H82 | 41 | 0 (~18%) | 1.15 | IC | -2049.5 | **-1561.08** | 9 | 69 | 77,708 |
| `IC_H82_MED_K41_S1` | H82 | 41 | 3 (~6%) | 1.15 | IC | -1958.9 | **-1771.15** | 11 | 61 | 87,166 |
| `IC_H82_SPACE_K41_S2` | H82 | 41 | 0 (~18%) | 1.15 | IC | -2062.4 | **-1974.50** | **1** | 47 | 93,182 |
| `IC_H82_MED_K58_S1` | H82 | 58 | 3 (~6%) | 1.15 | IC | -1606.7 | **-1590.56** | **1** | 59 | 76,548 |
| `IC_R83_SPACE_K41_S1` | R83 | 41 | 0 (~18%) | 1.15 | IC | -2054.9 | **-1683.53** | 12 | 65 | 83,683 |
| `IC_R83_MED_K58_S1` | R83 | 58 | 3 (~6%) | 1.15 | IC | -1899.9 | **-1337.15** | 26 | 69 | 71,393 |
| `MLE_H82_UNIF26_S1` | H82 | 26 | 0 (unif) | 0.00 | MLE | -7449.8 | **-7420.25** | 6 | 28 | 41,636 |
| `MLE_H82_FLAT41_S1` | H82 | 41 | 3 (flat) | 0.80 | MLE | -7125.7 | **-7043.39** | **2** | 47 | 49,644 |
| `MLE_R83_UNIF26_S1` | R83 | 26 | 0 (unif) | 0.00 | MLE | -7533.4 | **-7485.70** | **2** | 29 | 41,879 |
| `MLE_R83_FLAT41_S1` | R83 | 41 | 3 (flat) | 0.80 | MLE | -7321.4 | **-7220.14** | **1** | 47 | 53,671 |

*(Note: Cross-stride controls `S2_ON_S1` also recover strongly at `-1,337.90` IC and `-7,417.08` MLE because word-stepping leaves `rot` constant inside every word, giving broad cross-stride alignment sensitivity.)*

## 3. Target Results (`96 x 10M = 960M` Evals per `(Orbit, Objective)` = `5.760B` Target Evals)

| Target Run | Arch | $S_1$ | Objective | Best $E$ | `bt` | `K` | `sq` | `min_bt` | `min_K` | `max_sq` | Median $E$ |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `IC_H82_S1` | H82 | 1 | IC | **-229.52** | 10 | 80 | 18,160 | 9 | 80 | 18,250 | -205.16 |
| `IC_H82_S2` | H82 | 2 | IC | **-230.93** | 10 | 80 | 18,224 | 10 | 80 | 18,224 | -207.04 |
| `IC_R83_S1` | R83 | 1 | IC | **-256.33** | 4 | 80 | 18,015 | 4 | 79 | 19,213 | -196.40 |
| `MLE_H82_S1` | H82 | 1 | MLE | **-5424.04** | 42 | 74 | 20,296 | 22 | 74 | 20,296 | -5310.50 |
| `MLE_H82_S2` | H82 | 2 | MLE | **-5423.01** | 22 | 79 | 19,838 | 22 | 75 | 20,800 | -5318.08 |
| `MLE_R83_S1` | R83 | 1 | MLE | **-5513.76** | 38 | 79 | 21,843 | 17 | 75 | 21,843 | -5420.33 |

- **Zero target hits (`0/576` restarts at `bt = 0` across all 6 passes):**
  - Under **Zipfian IC**, target stays at `-256.33..-229.52` (**`>1,080` to `>1,740` energy units worse** than every Zipfian control `K = 41..58`).
  - Under **Entropy MLE**, target stays at `-5,513.76..-5,423.01` (**`>1,529` to `>2,061` energy units worse** than every flat/uniform control `K = 26..41`, including completely uniform `alpha = 0.0`).

## 4. Scope & Open Boundaries

- $S_1 \in \{0, 41\}$ exclusions are **formal deductive proofs** valid for any $K \le 82/83$.
- The scans on the 3 surviving canonical orbits (`H82 S1=1, 2` and `R83 S1=1`) are **calibrated heuristic recovery scans, NOT formal deductive exclusions**. Multi-delimiter stepping (`>= 2` triggers), nonzero base stride + frequent trigger (`S0 != 0` with `>= 10%` triggers), ultra-flat high-entropy plaintexts (`sq <= 38k`), and formal deductive proofs for $S_1 \notin \{0, 41\}$ remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/delim_step_rot_sa_scan.py`. Full hashes and metrics in [delim_step_rot_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/delim_step_rot_sa_scan.json).
