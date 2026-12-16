# N2293 — Complete 168-Orbit Blind Homotopy SA Scan for `82+1` Hidden-Card Triggered Asymmetric Displaced Neighbor-Pair Swaps (`swap(p+D, p+2D) + rot(S)`)

## 1. Model & Exact Symmetry Reduction

This experiment is the `82+1` hidden-card twin of `N2292` (User #16 #4 equivariant local swap; distinct from `N2263`/`N2264`/`N2278` `swap(p, p+D)` and `N2282` reflection-symmetric `swap(p-D, p+D)`):
- **Step:** Emit `c = deck[p]`; `swap(deck[p], deck[82])`; if `trig[p] == 1`: swap `deck[(p+D) % 82] <-> deck[(p+2D) % 82]`; rotate `deck[:82]` left by $S$.
- **Exact Symmetry Reduction:** Multiplicative unit scaling $u \in \mathbb{Z}_{82}^*$ (`40` odd units coprime to 41) preserves arbitrary trigger subsets `trig[0..81]` and maps $(D, S) \mapsto (uD, uS) \bmod 82$, collapsing all **6,642** non-trivial $(D \ne 0, S)$ pairs $\times\, 2^{82}$ triggers (`3.21e28` ciphers) losslessly into **168 canonical orbits**: `(D=1..81, S=1)`, `(D=1..81, S=2)`, `(1,41), (2,41), (41,41)`, and `(1,0), (2,0), (41,0)` (100% coverage asserted in code).
- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells), strictly the **60 weak ties** only, common `raw 1` reset, NO language/layout/class-size assumptions.
- **Script:** [hold2_trig_dispswap_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_trig_dispswap_sa_scan.py) (SHA-256 `9f9588c7cf2d8c161b7a49b03fd0f3a0e75a534dae2e49f689f7918cc6c9c935`), `1,558.31s` runtime (`5.270B` target evals). Exact true-key roundtrip (`ill=0, bt=0`) and independent re-evaluation of every reported endpoint were asserted.

## 2. Controls (`24 x 1.2M = 28.8M` Evals Each, Identical Budget to Scan)

| Control | $K$ | $(D, S)$ | Trigger Density | True $E$ | Best $E$ | `ill` | `bt` | `K` | `sq` | Exact (`ill=0,bt=0`) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `K26_D1_S1_T20` | 26 | (1, 1) | 20% | -2332.5 | **-2332.53** | **0** | **0** | 26 | 107,797 | **1/24** |
| `K37_D5_S2_T30` | 37 | (5, 2) | 30% | -2170.0 | **-2050.02** | 0 | 3 | 47 | 97,069 | 0/24 |
| `K41_D1_S1_T30` | 41 | (1, 1) | 30% | -2194.1 | **-2194.09** | **0** | **0** | 41 | 102,527 | **8/24** |
| `K41_D1_S0_T30` | 41 | (1, 0) | 30% | -1945.8 | **-2024.46** | **0** | **0** | 45 | 95,089 | **24/24** |
| `K58_D11_S1_T25` | 58 | (11, 1) | 25% | -1897.5 | **-1880.43** | **0** | **0** | 59 | 89,497 | **2/24** |
| `K58_D7_S2_T30` (boundary) | 58 | (7, 2) | 30% | -1699.7 | -1142.98 | 0 | 21 | 80 | 62,181 | 0/24 |
| `BOUNDARY_UNCOND100` | 41 | (7, 1) | 100% | -2078.5 | -746.60 | 0 | 39 | 82 | 48,391 | 0/24 |
| `NULL_WRONG_D` | 41 | (1,1)→(19,1) | 30% | -1787.8 | -1036.27 | 0 | 20 | 79 | 57,035 | 0/24 |
| `NULL_WRONG_S2` | 41 | (1,1)→(1,2) | 30% | -2247.0 | -1394.20 | 0 | 28 | 81 | 75,259 | 0/24 |

*(Note: `NULL_WRONG_D` and `NULL_WRONG_S2` retain partial signal `-1,036..-1,394` because 70% of steps in the planted cipher are pure `82+1` rotation `trig[p]=0`, which partially aligns with any same-parity `S`.)*

## 3. Target Scan (`168/168` Canonical Orbits) & Deep Pass (`5.270B` Target Evals)

- **Scan across all `168/168` canonical orbits (`24 x 1.2M` = `4.8384B` evals):**
  `min_best_E = -784.27` (median `-671.05`), `min_bt(ill=0) = 12` (`0/4,032` restarts at `bt=0`), `min_K = 78`, `max_sq = 52,061`.
- **Deep follow-up (`48 x 3M = 144M` evals each = `432M` evals) on top 3 orbits:**

| Deep Orbit $(D, S)$ | Best $E$ | `ill` | `bt` | `K` | `sq` | `min_bt(ill=0)` |
|---|---:|---:|---:|---:|---:|---:|
| `(49, 1)` | **-826.15** | 0 | 28 | 82 | 49,507 | 25 |
| `(14, 1)` | -794.73 | 0 | 44 | 82 | 51,715 | 27 |
| `(1, 1)` | -770.11 | 0 | 48 | 82 | 51,505 | 26 |

- **Zero target hits (`0/168` orbits):** Every orbit and deep pass stays **`>1,054` energy units worse** than every exact-recovery control (`K = 26..58`) and **`>1,223` worse** than `K37 S=2`.

## 4. Scope & Open Boundaries

- **Calibrated heuristic recovery scan, NOT a formal deductive exclusion.**
- Strong/exact recovery is verified for Zipfian plaintexts across `K = 26..58` at trigger densities `20%..30%` (including `S = 1`, `S = 0`, and near-exact `K37 S = 2`); denser `>= 50%` or unconditional swaps, `K >= 58` at even strides `S = 2`, flat/uniform or homophonic plaintexts (`sq <= 55,000`), and formal deductive proofs remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_trig_dispswap_sa_scan.py`. Full hashes and orbit table in [hold2_trig_dispswap_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_trig_dispswap_sa_scan.json).
