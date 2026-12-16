# N2286 — Complete 42-Orbit Blind SA Recovery Scan for Raw-83 (NO Hidden Card) Triggered Symmetric-Neighbor Swaps (`swap(p - D, p + D)` + Rotation)

## Model & Exact Symmetry Collapse
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). **NO hidden card**, no language, head-layout, class-size, or extra alignment assumptions.
- **Mechanism (raw 83-card complement of `N2282`, $6,806 \times 2^{83} \approx 6.58 \times 10^{28}$ ciphers):**
  ```python
  c = deck[p]
  if trig[p]:
      deck[(p - D) % 83], deck[(p + D) % 83] = deck[(p + D) % 83], deck[(p - D) % 83]
  deck[:] = deck[S:] + deck[:S]
  ```
- **Lossless symmetry reduction (`42` canonical orbits):** Because `83` is prime and `D <-> (83 - D)` gives the identical swap, unit scaling $u \in \mathbb{Z}_{83}^*$ (`82` units) collapses all `82 * 83 = 6,806` non-trivial `(D != 0, S)` pairs $\times 2^{83}$ triggers losslessly into **42 canonical orbits**: `(D=1..41, S=1)` plus `(1, 0)` (`100.00%` coverage programmatically verified).

## Algorithm & Budget
- **Script:** `experiments/deck83_sym_neighbor_sa_scan.py` (`SHA-256: 433e967b92447287cf41967eb3c5cc5429a4a4664c7a095b5965cf83351198f5`), runtime `848.92s` (`14m 09s`).
- Exact $O(1)$-rotation Numba raw-83 decryptor jointly optimizing `d0[0..82]` and `trig[0..82]` with homotopy stratified trigger initialization (`0%, 16%, ..., 80%`) minimizing $E = 5.0 \cdot \text{bt} + 1.5 \cdot K - 0.022 \sum \text{cnt}[p]^2$ (exact true-key roundtrip verified: `bt = 0`, `K = 41`).
- **Budget:** `24 x 1.5M = 36M` evals/orbit across all `42` orbits (`1.512B` scan evals) + `48 x 3M = 144M` deep follow-up on top 3 orbits (`432M` deep evals -> **`1.944B` target evals total**). Every endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.5M` Budget — `6 / 6` Exact `bt = 0` Recovery!)
| Control | `K_true` | `(D, S)` | `p_trig` | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `PLANT_K26_D1_S1_25PCT` | 26 | `(1, 1)` | `25%` | `-2,412.44` | `0` | `1 / 24` | `26` | `111,429` |
| `PLANT_K41_D1_S1_30PCT` | 41 | `(1, 1)` | `30%` | `-2,221.33` | `0` | `4 / 24` | `41` | `103,765` |
| `PLANT_K41_D5_S1_50PCT` | 41 | `(5, 1)` | `50%` | `-2,108.73` | `0` | `4 / 24` | `41` | `98,647` |
| `PLANT_K41_D17_S1_25PCT` | 41 | `(17, 1)` | `25%` | `-2,212.35` | `0` | `18 / 24` | `41` | `103,357` |
| `PLANT_K58_D7_S1_20PCT` | 58 | `(7, 1)` | `20%` | `-1,718.21` | `0` | `9 / 24` | `58` | `82,055` |
| `PLANT_K60_D11_S1_15PCT` | 60 | `(11, 1)` | `15%` | `-1,668.04` | `0` | `15 / 24` | `60` | `79,911` |
| `BOUNDARY_K41_D5_S1_100P` | 41 | `(5, 1)` | `100%` | `-744.31` | `31` | `0 / 24` | `83` | `46,537` |
| `NULL_WRONG_D` | 41 | `(5->29, 1)` | `25%` | `-774.24` | `31` | `0 / 24` | `81` | `47,761` |
| `NULL_WRONG_S0` | 41 | `(5->1, 1->0)` | `25%` | `-123.14` | `24` | `0 / 24` | `83` | `16,711` |

## Target Results Across All `42 / 42` Canonical Orbits (`0` Hits)
- **Scan summary (`42` orbits):** `min_best_E = -803.28` (median `-742.27`, max `-251.89`), `min_bt = 2`, `min_K = 79`, `max_sq = 50,745`, `0 / 42` orbits reach `bt = 0` or `E < -900`.
- **Deep `48 x 3M` follow-up on top 3 orbits:**
  - `(D=38, S=1)`: `E = -842.15`, `bt = 35` (`min_bt = 6`), `K = 83`, `sq = 51,893`
  - `(D=10, S=1)`: `E = -826.29`, `bt = 45` (`min_bt = 11`), `K = 83`, `sq = 53,445`
  - `(D=17, S=1)`: `E = -833.59`, `bt = 23` (`min_bt = 4`), `K = 83`, `sq = 48,777`
- Every target orbit stays `> 825` energy units worse than even the weakest `K = 60` triggered plant (`-1,668.04`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Exact `bt = 0` recovery verified across all `6/6` triggered Zipfian plants (`K = 26..60`, trigger densities `15%..50%`); dense `> 75%` unconditional swaps (`BOUNDARY` stayed at `-744.3`), flat/uniform or homophonic plaintexts (`sq <= 55,000`), and formal deductive proofs remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_sym_neighbor_sa_scan.py
```
Full 42-orbit table and hashes: `experiments/deck83_sym_neighbor_sa_scan.json`.
