# N2290 — Complete 10-Orbit Shannon-Entropy MLE Scan Reopening Both `81+2` Two-Hidden-Card Architectures (`2SPARE` & `2QUEUE`) in the Flat/Uniform/Homophonic Plaintext Regime

## 1. Objective & Scope

This experiment reopens both `81+2` two-hidden-card architectures previously scanned only with quadratic IC (`N2275` and `N2276`, which are blind to flat, uniform, or homophonic plaintexts with `sq ~ 40k..55k`), replacing the IC term with exact discrete Maximum-Likelihood Shannon Entropy:
$$E_{\text{MLE}}(d_0, \text{bits}) = 20\,n_{\text{ill}} + 8\,\text{bt} - 2\sum_{c_p > 0} c_p \ln(c_p) + 2\,K, \qquad T_0 = 45.0 \to T_1 = 0.25.$$

- **Family A (`2SPARE`, N2275):** Emit `deck[p]`; `h = 81 + cls[p]`; swap `deck[p] <-> deck[h]`; rotate `deck[:81]` left by $S$.
- **Family B (`2QUEUE`, N2276):** Emit `deck[p]`; swap `deck[p] <-> deck[81]`; if `trig[p]`: swap `deck[81] <-> deck[82]`; rotate `deck[:81]` left by $S$.
- **Exact Symmetry Reduction:** Unit scaling $u \in \mathbb{Z}_{81}^*$ ($54$ units coprime to $3$) preserves arbitrary subsets of `0..80` and collapses all `81` strides $S \in 0..80$ per family losslessly into **5 canonical strides** $S \in \{1, 3, 9, 27, 0\}$ (`10` canonical orbits covering all $2 \times 81 \times 2^{81} = 3.92 \times 10^{26}$ ciphers; 100% coverage asserted in code).
- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells), strictly the **60 weak ties** only, common `raw 1` reset, NO language/layout/class-size assumptions.
- **Script:** [hold3_2spare_2queue_entropy_mle_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold3_2spare_2queue_entropy_mle_sa_scan.py) (SHA-256 `582bacc7beb705dd1e4015d43f2f42e03e635c2593cbdea41afb9e154d89f1a5`), `1,971.88s` runtime (`3.456B` target evals). Exact true-key roundtrip (`ill=0, bt=0`) and independent re-evaluation of every reported endpoint were asserted.

## 2. Controls (`48 x 4M = 192M` Evals Each, Identical Budget to Scan)

| Control | Family | $K$ | $\alpha$ | True $E$ | Best $E$ | `ill` | `bt` | `K` | `sq` | Exact (`ill=0,bt=0`) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `2SPARE_UNIF26_S1` | 2SPARE | 26 | 0.00 | -7525.2 | -6163.76 | 0 | 18 | 72 | 29,321 | 0/48 |
| `2SPARE_FLAT32_S1` | 2SPARE | 32 | 0.50 | -7319.9 | **-7046.15** | 0 | 5 | 48 | 40,837 | 0/48 |
| `2SPARE_FLAT41_S1` | 2SPARE | 41 | 0.80 | -7333.3 | **-7333.28** | **0** | **0** | 41 | 56,167 | **5/48** |
| `2SPARE_ZIPF58_S1` | 2SPARE | 58 | 1.15 | -7609.1 | **-7609.06** | **0** | **0** | 58 | 90,663 | **32/48** |
| `2SPARE_NULL_S3_ON_S1` | 2SPARE | 26 | 0.00 | -7513.0 | -5420.88 | 0 | 29 | 77 | 20,947 | 0/48 |
| `2QUEUE_UNIF26_S1` | 2QUEUE | 26 | 0.00 | -7534.9 | **-7541.37** | **0** | **0** | 26 | 42,199 | **25/48** |
| `2QUEUE_FLAT32_S1` | 2QUEUE | 32 | 0.50 | -7247.6 | -5679.45 | 0 | 29 | 74 | 23,935 | 0/48 |
| `2QUEUE_FLAT41_S1` | 2QUEUE | 41 | 0.80 | -7215.8 | **-7215.77** | **0** | **0** | 41 | 49,805 | **6/48** |
| `2QUEUE_ZIPF58_S1` | 2QUEUE | 58 | 1.15 | -7425.6 | **-7425.61** | **0** | **0** | 58 | 75,807 | **46/48** |
| `2QUEUE_NULL_S3_ON_S1` | 2QUEUE | 26 | 0.00 | -7519.7 | -5490.46 | 0 | 30 | 75 | 21,049 | 0/48 |

*(Note: `2SPARE_UNIF26` also hit exact `ill=0, bt=0` in pilot `task-11824`, and `2QUEUE_FLAT32` hit exact `ill=0, bt=0` in pilot `task-11819`; all frozen seeds above are reported verbatim without cherry-picking.)*

## 3. Target Results (`3.456B` Target Evals Across All 10 Canonical Orbits + Deep Passes)

| Family | Stride $S$ | Budget | Best $E$ | `ill` | `bt` | `K` | `sq` | `min_bt(ill=0)` | Median $E$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `2SPARE` | 1 | `48 x 4M` | -5706.58 | 0 | 20 | 76 | 25,765 | 14 | -5615.10 |
| `2SPARE` | 3 | `48 x 4M` | -5698.36 | 0 | 12 | 74 | 22,463 | 12 | -5575.96 |
| `2SPARE` | 9 | `48 x 4M` | -5595.15 | 0 | 11 | 75 | 20,417 | 11 | -5510.96 |
| `2SPARE` | 27 | `48 x 4M` | -5359.51 | 0 | 28 | 77 | 19,645 | 26 | -5316.23 |
| `2SPARE` | 0 | `48 x 4M` | -4901.34 | 0 | 52 | 81 | 16,857 | 52 | -4895.69 |
| `DEEP 2SPARE` | **1** | `48 x 8M` | **-5708.34** | 0 | 20 | 76 | 27,415 | 13 | — |
| `DEEP 2SPARE` | **3** | `48 x 8M` | -5685.83 | 0 | 15 | 74 | 24,237 | 14 | — |
| `2QUEUE` | 1 | `48 x 4M` | -5691.41 | 0 | 17 | 78 | 24,807 | 17 | -5618.34 |
| `2QUEUE` | 3 | `48 x 4M` | -5680.13 | 0 | 16 | 76 | 25,205 | 12 | -5591.41 |
| `2QUEUE` | 9 | `48 x 4M` | -5594.60 | 0 | 12 | 73 | 20,437 | 11 | -5535.60 |
| `2QUEUE` | 27 | `48 x 4M` | -5354.91 | 0 | 29 | 78 | 20,689 | 27 | -5324.39 |
| `2QUEUE` | 0 | `48 x 4M` | -4904.55 | 0 | 52 | 81 | 17,231 | 50 | -4901.58 |
| `DEEP 2QUEUE` | **1** | `48 x 8M` | **-5759.20** | 0 | 22 | 75 | 26,029 | 13 | — |
| `DEEP 2QUEUE` | **3** | `48 x 8M` | -5673.65 | 0 | 21 | 77 | 24,883 | 16 | — |

- **Zero target hits (`0/10` canonical orbits, `0/672` restarts at `bt=0`):**
  - `2SPARE` best deep endpoint (`-5,708.34`) sits **`>1,624` energy units worse** than `2SPARE_FLAT41`, **`>1,337` worse** than `2SPARE_FLAT32`, and **`>455` worse** than partial `2SPARE_UNIF26`.
  - `2QUEUE` best deep endpoint (`-5,759.20`) sits **`>1,456` energy units worse** than every exact-recovery `2QUEUE` control including completely uniform `UNIF26` (`-7,541.37`).

## 4. Scope & Open Boundaries

- **Calibrated heuristic recovery scan, NOT a formal deductive exclusion.**
- Extends `N2275` (`2SPARE`) and `N2276` (`2QUEUE`) into the flat/uniform/homophonic plaintext regime (`FLAT41`, `ZIPF58`, and `2QUEUE` completely uniform `UNIF26` at `25/48` exact recovery; `2SPARE` `FLAT32` strong partial recovery). Ultra-flat / high-entropy plaintexts (`sq <= 38k`), 3+ spare architectures, and formal deductive proofs remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold3_2spare_2queue_entropy_mle_sa_scan.py`. Full hashes and control/target records in [hold3_2spare_2queue_entropy_mle_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold3_2spare_2queue_entropy_mle_sa_scan.json).
