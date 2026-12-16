# N2289 — Component-Preserving SA Scan of `2 x 41 + 1` Both-Banks-Rotating Bank-Selected Rotation Ciphers (`mode=0` Self-Bank & `mode=1` Other-Bank, All 1,600 Nonzero `(S0, S1)` Pairs)

## 1. Model & Motivation

This experiment closes the exact `41 + 41` both-banks-rotating gap left open by `N2280` (which deductively excluded all one-stationary-bank `41+41` architectures via $|B_{\text{active}}| \ge 45$, while exact CP-SAT showed that both-banks-rotating `41+41` admits `bt = 0` weak-tie witnesses at $K \le 82$):
- **State:** 82 active slots partitioned into Bank 0 (`0..40`, 41 slots) and Bank 1 (`41..81`, 41 slots), plus 1 hidden card (slot `82`).
- **Step:** Emit `c = deck[p]`, swap `deck[p] <-> deck[82]`, then rotate either the accessed bank (`mode=0`, self-bank) by $S_{\text{bank}(p)} \in \{1..40\}$ or the opposite bank (`mode=1`, other-bank) by $S_{1-\text{bank}(p)} \in \{1..40\}$.
- **Exact Symmetry Reduction:** Independent multiplicative scaling in $\mathbb{Z}_{41}^* \times \mathbb{Z}_{41}^*$ ($40 \times 40 = 1,600$ unit pairs) collapses all **1,600 nonzero `(S0, S1)` pairs** losslessly into **just 2 canonical orbits**: `(mode=0, S0=1, S1=1)` and `(mode=1, S0=1, S1=1)` (100% coverage asserted in code).
- **Weak-Tie Component Preservation:** Because tokens never leave their bank, every weak-tie connected component must stay wholly inside Bank 0 or wholly inside Bank 1. On [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json), the 82 peeled tokens (`raw[2, end)`, 1,018 cells) form 45 components of sizes `[20, 9, 6, 2, 2, 2, 2, 2, 1x37]`. Fixing the 20-token component in Bank 0 by symmetry yields **exactly 122 valid Bank-0/Bank-1 assignments** of the 8 non-singleton components (excluding only the 6 assignments where Bank 0 sums to 43 or 45 > 41).

## 2. Protocol, Controls & Verification

- **Corpus & Coordinates:** Strictly `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (1,027 body cells; 1,018 peeled tokens `raw[2, end)`), strictly the **60 weak ties** only, NO language/layout/class-size assumptions.
- **Script:** [hold2_2x41_bothrot_comp_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_2x41_bothrot_comp_sa_scan.py) (SHA-256 `dfff40fc2f0771122478d0d51c20a9e88cdccb1408eb4917c73fa3f3c73aaec5`), `746.84s` total runtime (`3.488B` target evals).
- **Exact Roundtrip & Re-evaluation:** Exact true-key roundtrip (`bt = 0`) asserted on both modes and both objectives; every reported SA endpoint passed independent re-evaluation and 82-symbol bijection assertions.
- **Two Complementary Objectives:**
  - **Zipfian-IC:** $E_{\text{IC}} = 5\,\text{bt} - 0.022\,\text{sq} + 1.5\,K$ ($T_0 = 25 \to 0.30$).
  - **Shannon-Entropy MLE (flat/uniform/homophonic):** $E_{\text{MLE}} = 4\,\text{bt} - 2\sum_{c>0} c\ln c + 2\,K$ ($T_0 = 50 \to 0.25$).
- **Target Budget:** Deterministic coverage of **all 122/122 valid non-singleton bank assignments** (`122 x 4M = 488M` evals per `(mode, objective)` = `1.952B` scan evals) + deep **`48 x 8M = 384M`** pass on the top 8 masks per `(mode, objective)` (`1.536B` deep evals; **`3.488B` target evals total**).

### Controls (`48 x 4M = 192M` evals each)

| Control | Mode | Objective | True $E$ | Best $E$ | `bt` | `K` | `sq` | Exact `bt=0` |
|---|---|---|---:|---:|---:|---:|---:|---:|
| `IC_M0_K41_ZIPF` | 0 | IC | -2798.76 | **-2798.76** | **0** | 41 | 130,012 | **45/48** |
| `IC_M0_K58_ZIPF` | 0 | IC | -2537.30 | **-2537.30** | **0** | 57 | 119,218 | **37/48** |
| `IC_M1_K41_ZIPF` | 1 | IC | -2777.78 | **-2777.78** | **0** | 40 | 128,990 | **17/48** |
| `IC_M1_K58_ZIPF` | 1 | IC | -2501.13 | **-2501.13** | **0** | 57 | 117,574 | **4/48** |
| `IC_NULL_M1_ON_M0` | 0→1 | IC | -2817.70 | -229.06 | 12 | 81 | 18,662 | 0/48 |
| `IC_NULL_M0_ON_M1` | 1→0 | IC | -2512.40 | -236.18 | 9 | 82 | 18,372 | 0/48 |
| `MLE_M0_FLAT41` ($\alpha=0.8$) | 0 | MLE | -7330.67 | **-7330.67** | **0** | 41 | 61,184 | **48/48** |
| `MLE_M1_UNIF26` ($\alpha=0.0$) | 1 | MLE | -7433.60 | **-7433.60** | **0** | 26 | 40,592 | **8/48** |
| `MLE_M1_FLAT41` ($\alpha=0.8$) | 1 | MLE | -7199.60 | **-7199.60** | **0** | 41 | 54,322 | **47/48** |
| `MLE_M0_UNIF26` ($\alpha=0.0$, boundary) | 0 | MLE | -7445.00 | -5505.40 | 33 | 75 | 20,480 | 0/48 |
| `MLE_NULL_M1_ON_M0` | 0→1 | MLE | -7452.60 | -5407.16 | 44 | 73 | 19,026 | 0/48 |
| `MLE_NULL_M0_ON_M1` | 1→0 | MLE | -7277.90 | -5465.40 | 49 | 68 | 19,266 | 0/48 |

## 3. Target Results (All 122/122 Non-Singleton Bank Assignments + Deep Pass)

| Run | Mode | Objective | Budget | Best $E$ | `bt` | `K` | `sq` | `min_bt` | `min_K` | `max_sq` | `bt=0` |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `TARGET IC_M0` | 0 | IC | `122 x 4M` | -343.84 | 22 | 82 | 26,220 | 8 | 80 | 28,982 | 0/122 |
| `DEEP IC_M0` | 0 | IC | `48 x 8M` | -343.82 | 18 | 82 | 25,310 | 5 | 80 | 27,062 | 0/48 |
| `TARGET IC_M1` | 1 | IC | `122 x 4M` | -304.48 | 15 | 82 | 22,840 | 5 | 80 | 23,790 | 0/122 |
| `DEEP IC_M1` | 1 | IC | `48 x 8M` | -300.80 | 19 | 82 | 23,582 | 9 | 79 | 23,686 | 0/48 |
| `TARGET MLE_M0` | 0 | MLE | `122 x 4M` | -5593.00 | 50 | 73 | 23,844 | 32 | 69 | 25,718 | 0/122 |
| `DEEP MLE_M0` | 0 | MLE | `48 x 8M` | -5604.62 | 32 | 77 | 23,186 | 32 | 70 | 24,664 | 0/48 |
| `TARGET MLE_M1` | 1 | MLE | `122 x 4M` | -5577.24 | 43 | 74 | 22,712 | 35 | 68 | 23,106 | 0/122 |
| `DEEP MLE_M1` | 1 | MLE | `48 x 8M` | -5572.38 | 38 | 71 | 21,402 | 33 | 68 | 23,054 | 0/48 |

- **Zero target hits across all 4 passes (`3.488B` evals):**
  - Under **Zipfian IC**, target stays at `-343.84` / `-304.48` (`>2,157` energy units worse than every Zipfian control `K = 41..58`).
  - Under **Entropy MLE**, target stays at `-5,604.62` / `-5,577.24` (`>1,594` energy units worse than every recovered flat/uniform control).

## 4. Scope & Open Boundaries

- **Calibrated heuristic recovery scan, NOT a formal deductive exclusion.** Exact CP-SAT proves `bt = 0` witnesses exist at high alphabet size ($K \le 82$) for both modes.
- Sensitivity is verified for natural-language Zipfian plaintexts ($K = 41..58$) on both modes and flat/uniform plaintexts ($K = 26..41$, $\alpha = 0.0..0.8$; note boundary `MLE_M0_UNIF26` at seed `228920` did not recover in `48 x 4M`, though `M0_K26_UNIF_MLE` recovered in pilot calibration). Ultra-flat / high-entropy plaintexts (`sq <= 38k`), unequal bank splits $B_0 \ne 41$, and formal deductive $K_{\min}$ lower bounds remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_2x41_bothrot_comp_sa_scan.py`. Full hashes and metrics in [hold2_2x41_bothrot_comp_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_2x41_bothrot_comp_sa_scan.json).
