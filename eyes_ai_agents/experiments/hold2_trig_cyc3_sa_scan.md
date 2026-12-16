# N2295 — Complete 164-Orbit Blind Homotopy SA Scan for `82+1` Hidden-Card Binary-Triggered Moving 3-Cycles (`cycle3(p, p+D, p+2D) + rot(S)`)

## 1. Model & Exact Symmetry Reduction

This experiment is the `82+1` hidden-card twin of `N2285` (testing even order-3 local 3-card slides in $A_{82}$ paired with the hidden-card no-double layer):
- **Step:** Emit `c = deck[p]`; `swap(deck[p], deck[82])`; if `trig[p] == 1`: `(deck[p], deck[(p+D)%82], deck[(p+2D)%82]) <- (deck[(p+D)%82], deck[(p+2D)%82], deck[p])`; rotate `deck[:82]` left by $S$.
- **Exact Symmetry Reduction:** Non-degenerate 3-cycles require $D \notin \{0, 41\}$ (`80` values of $D$, `82` values of $S$ = `6,560` pairs). Multiplicative unit scaling $u \in \mathbb{Z}_{82}^*$ (`40` odd units coprime to 41) preserves arbitrary trigger subsets `trig[0..81]` and maps $(D, S) \mapsto (uD, uS) \bmod 82$, collapsing all **6,560** pairs $\times\, 2^{82}$ triggers (`3.17e28` ciphers) losslessly into **164 canonical orbits**: `(D != 41, S=1)` (`80`), `(D != 41, S=2)` (`80`), `(1, 41), (2, 41)`, and `(1, 0), (2, 0)` (100% coverage asserted in code).
- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells), strictly the **60 weak ties** only, common `raw 1` reset, NO language/layout/class-size assumptions.
- **Script:** [hold2_trig_cyc3_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_trig_cyc3_sa_scan.py) (SHA-256 `7d0d58e0e09814444aac831209a72b08c5d0781582f8c095ac7c0c8dc656a7ab`), `1,775.88s` runtime (`5.155B` target evals). Exact true-key roundtrip (`ill=0, bt=0`) and independent re-evaluation of every reported endpoint were asserted.

## 2. Controls (`24 x 1.2M = 28.8M` Evals Each, Identical Budget to Scan)

| Control | $K$ | $(D, S)$ | Trigger Density | True $E$ | Best $E$ | `ill` | `bt` | `K` | `sq` | Exact (`ill=0,bt=0`) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `K26_D1_S1_T20` | 26 | (1, 1) | 20% | -2654.0 | **-2654.04** | **0** | **0** | 26 | 122,411 | **21/24** |
| `K37_D5_S2_T25` | 37 | (5, 2) | 25% | -2322.4 | **-2322.41** | **0** | **0** | 37 | 108,087 | **5/24** |
| `K41_D7_S1_T30` | 41 | (7, 1) | 30% | -2114.1 | **-2114.15** | **0** | **0** | 41 | 98,893 | **10/24** |
| `K41_D1_S0_T30` | 41 | (1, 0) | 30% | -1987.3 | **-2010.60** | **0** | **0** | 45 | 94,459 | **17/24** |
| `K58_D11_S1_T20` | 58 | (11, 1) | 20% | -1977.1 | **-1977.11** | **0** | **0** | 56 | 93,687 | **1/24** |
| `K58_D13_S2_T20` | 58 | (13, 2) | 20% | -1819.6 | **-1628.52** | 0 | 34 | 78 | 87,069 | 0/24 |
| `BOUNDARY_UNCOND100` | 41 | (7, 1) | 100% | -1922.2 | **-1486.02** | 0 | 12 | 74 | 75,319 | 0/24 |
| `NULL_WRONG_D` | 41 | (7,1)→(19,1) | 30% | -2113.8 | -1071.31 | 0 | 32 | 67 | 60,537 | 0/24 |
| `NULL_WRONG_S2` | 41 | (7,1)→(7,2) | 30% | -2297.2 | -868.77 | 0 | 43 | 81 | 54,785 | 0/24 |

## 3. Target Scan (`164/164` Canonical Orbits) & Deep Pass (`5.155B` Target Evals)

- **Scan across all `164/164` canonical orbits (`24 x 1.2M` = `4.7232B` evals):**
  `min_best_E = -817.15` (median `-700.60`), `min_bt(ill=0) = 11` (`0/3,936` restarts at `bt=0`), `min_K = 78`, `max_sq = 52,255`.
- **Deep follow-up (`48 x 3M = 144M` evals each = `432M` evals) on top 3 orbits:**

| Deep Orbit $(D, S)$ | Best $E$ | `ill` | `bt` | `K` | `sq` | `min_bt(ill=0)` |
|---|---:|---:|---:|---:|---:|---:|
| `(71, 1)` | **-915.50** | 0 | 38 | 82 | 55,841 | 28 |
| `(30, 1)` | -838.18 | 0 | 48 | 82 | 54,599 | 28 |
| `(60, 1)` | -828.91 | 0 | 46 | 81 | 53,655 | 27 |

- **Zero target hits (`0/164` orbits):** Every orbit and deep pass stays **`>1,061` energy units worse** than every exact-recovery control (`K = 26..58`), **`>713` worse** than `K58 S=2`, and **`>570` worse** than even the `100%` unconditional 3-cycle boundary (`-1,486.02`).

## 4. Scope & Open Boundaries

- **Calibrated heuristic recovery scan, NOT a formal deductive exclusion.**
- Strong/exact recovery is verified for Zipfian plaintexts across `K = 26..58` (`S=1, 2, 0`, trigger densities `20%..30%`, and even `100%` unconditional 3-cycles at `K = 41`); flat/uniform or homophonic plaintexts (`sq <= 55,000`), signed bidirectional 3-cycles, and formal deductive proofs remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_trig_cyc3_sa_scan.py`. Full hashes and orbit table in [hold2_trig_cyc3_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_trig_cyc3_sa_scan.json).
