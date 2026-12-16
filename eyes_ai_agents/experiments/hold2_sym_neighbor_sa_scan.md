# N2282 — Complete 84-Orbit Blind SA Recovery Scan for `82+1` Triggered Symmetric-Neighbor Swaps (`swap(p - D, p + D)` + Rotation)

## Model & Exact Symmetry Collapse
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells; `1,018` peeled tokens `raw[2, end)` after `hold2_sched.trace`).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). No language, head-layout, class-size, or extra alignment assumptions.
- **Mechanism (User #16 #4's *"Exchange symmetric neighbours"*, $6,560 \times 2^{82} \approx 3.17 \times 10^{28}$ ciphers):**
  ```python
  c = deck[p]
  deck[p], deck[82] = deck[82], deck[p]
  if trig[p]:
      deck[(p - D) % 82], deck[(p + D) % 82] = deck[(p + D) % 82], deck[(p - D) % 82]
  deck[:82] = deck[S:82] + deck[:S]
  ```
  Unlike moving swaps `swap(p, p + D)` (`N2263/N2268/N2269/N2278`), this leaves the newly inserted hidden card at slot `p` untouched and exchanges its two symmetric neighbors `(p - D)` and `(p + D)`. (`D in {0, 41}` is a no-op, already excluded by `N2260/N2271`.)
- **Lossless symmetry reduction (`84` canonical orbits):** `D` and `(82 - D)` are identical, and odd unit scaling $u \in \mathbb{Z}_{82}^*$ (`40` units) collapses all `80 * 82 = 6,560` non-trivial `(D, S)` pairs $\times 2^{82}$ trigger subsets losslessly into exactly **84 canonical orbits**:
  - `S = 1, D = 1..40` (`40` orbits -> `3,200` pairs)
  - `S = 2, D = 1..40` (`40` orbits -> `3,200` pairs)
  - `S = 41, D in {1, 2}` (`2` orbits -> `80` pairs)
  - `S = 0, D in {1, 2}` (`2` orbits -> `80` pairs)
  Programmatically verified to cover `6,560 / 6,560` (`100.00%`) of all non-trivial pairs.

## Algorithm & Budget
- **Script:** `experiments/hold2_sym_neighbor_sa_scan.py` (`SHA-256: 79d1bb6d53a17d6398a70db548a696a7f5ddd4feb05bdc7ea8a8cb834f528589`), runtime `1,524.21s` (`25m 24s`).
- Exact $O(1)$-rotation Numba 82-token decryptor jointly optimizing `d1[0..81]` and `trig[0..81]` with homotopy stratified trigger initialization (`0%, 16%, 32%, 48%, 64%, 80%`) minimizing $E = 5.0 \cdot \text{bt} + 1.5 \cdot K - 0.022 \sum \text{cnt}[p]^2$ (exact true-key roundtrip verified: `bt = 0`, `K = 41`).
- **Budget:** `24 x 1.5M = 36M` evals/orbit across all `84` orbits (`3.024B` scan evals) + `48 x 3M = 144M` deep follow-up on top 3 orbits (`432M` deep evals -> **`3.456B` target evals total**). Every endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.5M` Budget)
| Control | `K_true` | `(D, S)` | `p_trig` | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `PLANT_K30_D1_S1_25PCT` | 30 | `(1, 1)` | `25%` | `-2,368.88` | `0` | `4 / 24` | `30` | `109,722` |
| `PLANT_K41_D1_S1_25PCT` | 41 | `(1, 1)` | `25%` | `-1,872.04` | `0` | `3 / 24` | `41` | `87,888` |
| `PLANT_K41_D5_S1_50PCT` | 41 | `(5, 1)` | `50%` | `-1,824.25` | `0` | `3 / 24` | `41` | `85,716` |
| `PLANT_K41_D9_S2_25PCT` | 41 | `(9, 2)` | `25%` | `-1,710.95` | `4` | `0 / 24` | `57` | `82,566` |
| `PLANT_K58_D7_S2_20PCT` | 58 | `(7, 2)` | `20%` | `-1,830.73` | `6` | `0 / 24` | `74` | `89,624` |
| `PLANT_K60_D11_S1_15PCT` | 60 | `(11, 1)` | `15%` | `-1,492.37` | `0` | `11 / 24` | `60` | `71,926` |
| `BOUNDARY_K41_D5_S1_100P` | 41 | `(5, 1)` | `100%` | `-1,004.77` | `39` | `0 / 24` | `82` | `60,126` |
| `NULL_WRONG_D` | 41 | `(5->19, 1)` | `25%` (`S` matched) | `-1,321.22` | `15` | `0 / 24` | `62` | `67,692` |
| `NULL_WRONG_S` | 41 | `(5, 1->2)` | `25%` | `-596.60` | `37` | `0 / 24` | `81` | `41,050` |

## Target Results Across All `84 / 84` Canonical Orbits (`0` Hits)
- **Scan summary (`84` orbits):** `min_best_E = -724.14` (median `-513.20`, max `-209.01`), `min_bt = 9`, `min_K = 79`, `max_sq = 48,052`, `0 / 84` orbits reach `bt = 0` or `E < -800`.
- **Deep `48 x 3M` follow-up on top 3 orbits:**
  - `(D=10, S=1)`: `E = -689.17`, `bt = 45` (`min_bt = 25`), `K = 82`, `sq = 47,144`
  - `(D=7, S=1)`: `E = -715.52`, `bt = 42` (`min_bt = 18`), `K = 82`, `sq = 47,660`
  - `(D=28, S=1)`: `E = -709.94`, `bt = 34` (`min_bt = 25`), `K = 82`, `sq = 45,588`
- Every target orbit stays `> 768` energy units worse than every triggered `K = 30..60` matched plant (`-2,368.88 .. -1,492.37`) and `> 280` energy units worse than even the `100%`-unconditional boundary plant (`-1,004.77`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Sensitive to Zipfian/natural-language IC (`K = 30..60`, trigger densities `15%..50%`, partial sensitivity at `100%` unconditional); dense `> 75%` unconditional swaps at higher `K`, flat/uniform or homophonic plaintexts (`sq <= 50,000`), asymmetric displaced swaps `swap(p + A, p + B)` with `A + B != 0`, and formal deductive proofs remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_sym_neighbor_sa_scan.py
```
Full orbit table and hashes: `experiments/hold2_sym_neighbor_sa_scan.json`.
