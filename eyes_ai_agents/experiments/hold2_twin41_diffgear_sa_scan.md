# N2279 — Complete 23-Orbit Blind SA Recovery Scan for `41 x 2 + 1` Differential-Gear Twin-41-Wheel Ciphers

## Model & Exact Symmetry Collapse
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells; `1,018` peeled tokens `raw[2, end)` after `hold2_sched.trace`).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). No language, head-layout, class-size, or extra alignment assumptions.
- **Mechanism (two independent 41-card wheels + 1 hidden card, $41^3 \times 2^{82} \approx 3.33 \times 10^{29}$ ciphers):**
  ```python
  bank, s = p // 41, p % 41
  c = deck[p]
  deck[p], deck[82] = deck[82], deck[p]
  if trig[p]:
      deck[s], deck[41 + (s + A) % 41] = deck[41 + (s + A) % 41], deck[s]
  deck[0:41] = deck[S0:41] + deck[0:S0]
  deck[41:82] = deck[41 + S1:82] + deck[41:41 + S1]
  ```
  Structurally guarantees `lag-1 == 0`, all `83` output symbols, exact reversibility, and `100%` perfect isomorphs for arbitrary differential wheel speeds `(S0, S1) mod 41` — including counter-rotating twin 41-card wheels `(1, 40)`, one rotating + one stationary bank `(1, 0)`, and all differential gear ratios `(1, r)` (strictly generalizing single-ring opposite-slot swaps `S0 == S1 mod 41`).
- **Lossless symmetry reduction (`23` canonical orbits):**
  1. Shifting bank 1 by `-A` eliminates `A` completely (`A = 0` without loss of generality).
  2. Scaling both banks by $u \in \mathbb{Z}_{41}^*$ (`40` units, `41` prime) scales `(S0, S1) -> (u*S0, u*S1) mod 41`.
  3. Swapping bank 0 <-> bank 1 identifies `(S0, S1)` with `(S1, S0)` and `(1, r)` with `(1, r^{-1} mod 41)`.
  -> All `41^3 = 68,921` `(A, S0, S1)` triples collapse losslessly into exactly **23 canonical orbits**: `(0, 0), (1, 0), (1, 1), (1, 40)`, plus `19` inverse-pair representatives `(1, r)` (programmatically verified to cover `1,681 / 1,681` `(S0, S1)` pairs = `68,921` triples).

## Algorithm & Budget
- **Script:** `experiments/hold2_twin41_diffgear_sa_scan.py` (`SHA-256: 701d0370c998e46b463c5f27e1078fc26461c6171999461ded4f7073e7427b41`), runtime `1,307.53s` (`21m 48s`).
- Exact $O(1)$-rotation Numba twin-41 decryptor jointly optimizing `d1[0..81]` and `trig[0..81]` minimizing $E = 5.0 \cdot \text{bt} + 1.5 \cdot K - 0.022 \sum \text{cnt}[p]^2$ (with stratified initial trigger densities `0%, 20%, 40%, 60%, 80%, 100%`, cross-bank swaps, random swaps, trigger flips, and synchronized 41-slot cyclic shifts).
- **Budget:** `48 x 2M = 96M` evals/orbit across all `23` orbits (`2.208B` scan evals) + `48 x 4M = 192M` deep follow-up on the top 3 orbits (`576M` deep evals -> **`2.784B` target evals total**). Every reported endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `48 x 2M` Budget — `7 / 7` Exact `bt = 0` Recovery!)
| Control | `K_true` | `(S0, S1)` | Trigger / Layout | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---|---|---:|---:|---:|---:|---:|
| `PLANT_K30_1_40_HALF` | 30 | `(1, 40)` | `50%` | `-2,385.78` | `0` | `42 / 48` | `30` | `110,490` |
| `PLANT_K41_1_40_BANK0` | 41 | `(1, 40)` | `30%`, single-bank Finnish | `-1,808.19` | `0` | `28 / 48` | `41` | `84,986` |
| `PLANT_K41_1_40_DENSE80` | 41 | `(1, 40)` | `80%` | `-2,031.67` | `0` | `14 / 48` | `41` | `95,144` |
| `PLANT_K41_1_0_HALF` | 41 | `(1, 0)` | `50%` | `-2,184.52` | `0` | `1 / 48` | `42` | `102,160` |
| `PLANT_K58_1_7_HALF` | 58 | `(1, 7)` | `50%` | `-1,885.18` | `0` | `6 / 48` | `56` | `89,508` |
| `PLANT_K60_1_13_SPARSE` | 60 | `(1, 13)` | `25%` | `-1,877.02` | `0` | `22 / 48` | `59` | `89,342` |
| `BOUNDARY_K41_1_40_ALL1` | 41 | `(1, 40)` | **`100%` unconditional** | `-2,078.00` | `0` | `2 / 48` | `40` | `97,182` |
| `NULL_WRONG_S1` | 41 | `(1, 40->13)` | `50%` (bank 0 still matched) | `-1,091.23` | `36` | `0 / 48` | `82` | `63,374` |
| `NULL_WRONG_S0_S1` | 41 | `(1, 7->0, 0)` | `50%` | `-38.63` | `34` | `0 / 48` | `82` | `15,074` |

## Target Results Across All `23 / 23` Canonical Orbits (`0` Hits)
- **Scan summary (`23` orbits):** `min_best_E = -680.08` (median `-643.02`, max `-72.60`), `min_bt = 11`, `min_K = 80`, `max_sq = 45,822`, `0 / 23` orbits reach `bt = 0` or `E < -700`.
- **Deep `48 x 4M` follow-up on top 3 orbits:**
  - `(S0=1, S1=11)`: `E = -690.85`, `bt = 32` (`min_bt = 20`), `K = 82`, `sq = 44,266`
  - `(S0=1, S1=20)`: `E = -674.74`, `bt = 40` (`min_bt = 25`), `K = 82`, `sq = 45,352`
  - `(S0=1, S1=10)`: `E = -677.87`, `bt = 32` (`min_bt = 23`), `K = 82`, `sq = 43,676`
- Every target orbit stays `> 1,117` energy units worse than the weakest of the `7 / 7` matched Zipfian plants (`-2,385.78 .. -1,808.19`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Sensitive across `K = 30..60`, trigger densities `25%..100%` (including unconditional `100%` swaps and single-bank Finnish `K = 41` layouts); flat/uniform or homophonic plaintexts (`sq <= 50,000`), within-bank moving swaps combined with differential speeds `(S0 != S1)`, and formal deductive `K_min` proofs for `S0 != S1` remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_twin41_diffgear_sa_scan.py
```
Full orbit table and hashes: `experiments/hold2_twin41_diffgear_sa_scan.json`.
