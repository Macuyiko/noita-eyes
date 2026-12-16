# N2292 — Complete 83-Orbit Blind Homotopy SA Scan for Raw-83 Triggered Asymmetric Displaced Neighbor-Pair Swaps (`swap(p+D, p+2D) + rot(S)`)

## 1. Model & Exact Symmetry Reduction

This experiment tests the canonical asymmetric equivariant neighbor-pair swap on an 83-card deck without a hidden card (User #16 #4, distinct from `N2272`/`N2281` `swap(p, p+D)` where `p` is swapped and `N2286` `swap(p-D, p+D)` where the swap is reflection-symmetric about `p`):
- **Step:** Emit `c = deck[p]`; if `trig[p] == 1`: swap `deck[(p+D) % 83] <-> deck[(p+2D) % 83]`; rotate `deck[:83]` left by $S$.
- **Exact Symmetry Reduction:** Prime-83 unit scaling $u \in \mathbb{Z}_{83}^*$ ($82$ units) preserves arbitrary trigger subsets `trig[0..82]` and maps $(D, S) \mapsto (uD, uS) \bmod 83$, collapsing all **6,806** non-trivial $(D \ne 0, S)$ pairs $\times\, 2^{83}$ triggers (`6.58e28` ciphers) losslessly into **83 canonical orbits**: $(D = 1..82, S = 1)$ plus $(D = 1, S = 0)$ (100% coverage asserted in code).
- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (`1,027` body cells), strictly the **60 weak ties** only, common `raw 1` reset, NO language/layout/class-size assumptions.
- **Script:** [deck83_trig_dispswap_sa_scan.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/deck83_trig_dispswap_sa_scan.py) (SHA-256 `9810f7bcd200c9d2c1413545af555c836db4cd8c4540c1e0467d27e7012d8229`), `1,285.13s` runtime (`3.708B` target evals). Exact true-key roundtrip (`bt = 0`) and independent re-evaluation of every reported endpoint were asserted.

## 2. Controls (`24 x 1.5M = 36M` Evals Each, Identical Budget to Scan)

| Control | $K$ | $(D, S)$ | Trigger Density | True $E$ | Best $E$ | `bt` | `K` | `sq` | Exact `bt=0` |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| `K26_D1_S1_T20` | 26 | (1, 1) | 20% | -2640.3 | **-2640.31** | **0** | 26 | 121,787 | **7/24** |
| `K37_D5_S1_T30` | 37 | (5, 1) | 30% | -1961.2 | **-1961.22** | **0** | 37 | 91,669 | **8/24** |
| `K41_D1_S1_T35` | 41 | (1, 1) | 35% | -1973.5 | **-1973.52** | **0** | 41 | 92,501 | **5/24** |
| `K41_D1_S0_T30` | 41 | (1, 0) | 30% | -2029.9 | **-2100.07** | **0** | 40 | 98,185 | **23/24** |
| `K58_D11_S1_T35` | 58 | (11, 1) | 35% | -1804.8 | **-1804.85** | **0** | 58 | 85,993 | **5/24** |
| `K60_D29_S1_T50` (boundary) | 60 | (29, 1) | 50% | -1693.6 | -936.25 | 34 | 81 | 55,807 | 0/24 |
| `BOUNDARY_UNCOND100` | 41 | (7, 1) | 100% | -2051.9 | -639.42 | 39 | 82 | 43,519 | 0/24 |
| `NULL_WRONG_D` | 41 | (1,1)→(19,1) | 35% | -1955.2 | -616.38 | 32 | 83 | 40,949 | 0/24 |
| `NULL_WRONG_S0` | 41 | (1,1)→(1,0) | 35% | -2013.7 | -102.41 | 29 | 83 | 16,905 | 0/24 |

## 3. Target Scan (`83/83` Canonical Orbits) & Deep Pass (`3.708B` Target Evals)

- **Scan across all `83/83` canonical orbits (`24 x 1.5M` = `2.988B` evals):**
  `min_best_E = -843.13` (median `-755.86`), `min_bt = 0` (noise `K=83` restarts on `(16, 1)` and `(19, 1)`), `min_K = 79`, `max_sq = 52,165`.
- **Deep follow-up (`48 x 3M = 144M` evals each = `720M` evals) on top 3 orbits + both `min_bt=0` orbits:**

| Deep Orbit $(D, S)$ | Best $E$ | `bt` | `K` | `sq` | `min_bt` |
|---|---:|---:|---:|---:|---:|
| `(20, 1)` | **-854.10** | 34 | 83 | 52,209 | 10 |
| `(27, 1)` | -846.89 | 26 | 82 | 49,995 | 13 |
| `(16, 1)` | -810.91 | 35 | 83 | 50,473 | 4 |
| `(19, 1)` | -801.85 | 19 | 83 | 46,425 | 3 |
| `(44, 1)` | -782.60 | 37 | 83 | 49,641 | 6 |

- **Zero target hits (`0/83` orbits):** Every orbit and deep pass stays **`>950` energy units worse** than every exact-recovery control (`K = 26..58`, trigger densities `20%..35%`).

## 4. Scope & Open Boundaries

- **Calibrated heuristic recovery scan, NOT a formal deductive exclusion.**
- Exact `bt = 0` recovery is verified for Zipfian plaintexts across `K = 26..58` at trigger densities `20%..35%` (both `S != 0` and `S = 0`); denser `>= 50%` triggered or unconditional swaps, flat/uniform or homophonic plaintexts (`sq <= 55,000`), the `82+1` hidden-card twin (`N2293` candidate), and formal deductive proofs remain open.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_trig_dispswap_sa_scan.py`. Full hashes and orbit table in [deck83_trig_dispswap_sa_scan.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/deck83_trig_dispswap_sa_scan.json).
