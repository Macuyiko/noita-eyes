# N2285 — Complete 83-Orbit Blind SA Recovery Scan for Raw-83 (NO Hidden Card) Triggered Moving 3-Cycles / Local 3-Card Slides (`A_83` Even Order-3 Permutations)

## Model & Exact Symmetry Collapse
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). **NO hidden card**, no language, head-layout, class-size, or extra alignment assumptions.
- **Mechanism (first order-3 even-permutation $A_{83}$ local-slide / mini-Chaocipher family tested under the weak policy, $6,806 \times 2^{83} \approx 6.58 \times 10^{28}$ ciphers):**
  ```python
  c = deck[p]
  if trig[p]:
      q1, q2 = (p + D) % 83, (p + 2 * D) % 83
      deck[p], deck[q1], deck[q2] = deck[q1], deck[q2], deck[p]
  deck[:] = deck[S:] + deck[:S]
  ```
  For `D = 1`, slides `(p, p+1, p+2)` left by 1; for `D = 82 = -1`, slides `(p, p-1, p-2)` right by 1; generalizes to every nonzero `D in 1..82`.
- **Lossless symmetry reduction (`83` canonical orbits):** Because `83` is prime, unit scaling $u \in \mathbb{Z}_{83}^*$ (`82` units) collapses all `82 * 83 = 6,806` non-trivial `(D != 0, S)` pairs $\times 2^{83}$ triggers losslessly into **83 canonical orbits**: `(D=1..82, S=1)` plus `(1, 0)` (`100.00%` coverage programmatically verified).

## Algorithm & Budget
- **Script:** `experiments/deck83_trig_cyc3_sa_scan.py` (`SHA-256: d83e6558e9ab42abeaf917bbcb6b574089ec142aefaf89f297e682024aa8faa9`), runtime `1,567.75s` (`26m 08s`).
- Exact $O(1)$-rotation Numba raw-83 decryptor jointly optimizing `d0[0..82]` and `trig[0..82]` with homotopy stratified trigger initialization (`0%, 16%, ..., 80%`) minimizing $E = 5.0 \cdot \text{bt} + 1.5 \cdot K - 0.022 \sum \text{cnt}[p]^2$ (exact true-key roundtrip verified: `bt = 0`, `K = 41`).
- **Budget:** `24 x 1.5M = 36M` evals/orbit across all `83` orbits (`2.988B` scan evals) + `48 x 3M = 144M` deep follow-up on top 3 orbits plus the `min_bt == 0` anomaly orbit `(19, 1)` (`576M` deep evals -> **`3.564B` target evals total**). Every endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.5M` Budget)
| Control | `K_true` | `(D, S)` | `p_trig` | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `PLANT_K26_D1_S1_30PCT` | 26 | `(1, 1)` | `30%` | `-1,421.52` | `33` | `0 / 24` | `79` | `77,501` |
| `PLANT_K41_D1_S1_30PCT` | 41 | `(1, 1)` | `30%` | `-2,075.07` | `0` | `1 / 24` | `41` | `97,117` |
| `PLANT_K41_D5_S1_50PCT` | 41 | `(5, 1)` | `50%` | `-1,477.69` | `20` | `0 / 24` | `77` | `76,963` |
| `PLANT_K41_D82_S1_25PCT` | 41 | `(82, 1)` | `25%` | `-1,752.16` | `0` | `19 / 24` | `41` | `82,439` |
| `PLANT_K58_D7_S1_20PCT` | 58 | `(7, 1)` | `20%` | `-1,735.99` | `0` | `19 / 24` | `57` | `82,795` |
| `PLANT_K60_D17_S1_15PCT` | 60 | `(17, 1)` | `15%` | `-1,783.72` | `0` | `12 / 24` | `59` | `85,101` |
| `BOUNDARY_K41_D1_S1_100P` | 41 | `(1, 1)` | `100%` | `-901.59` | `29` | `0 / 24` | `81` | `53,095` |
| `NULL_WRONG_D` | 41 | `(5->29, 1)` | `30%` | `-837.03` | `37` | `0 / 24` | `82` | `52,047` |
| `NULL_WRONG_S0` | 41 | `(5->1, 1->0)` | `30%` | `-163.68` | `22` | `0 / 24` | `83` | `18,099` |

## Target Results Across All `83 / 83` Canonical Orbits (`0` Signal Hits)
- **Scan summary (`83` orbits):** `min_best_E = -834.18` (median `-745.70`, max `-259.11`), `min_K = 79`, `max_sq = 51,475`, `0 / 83` orbits reach `E < -900`. One noise restart at `(D=19, S=1)` reached `min_bt = 0` at `K = 83` (pure noise `E = -773.98`) and was automatically routed to deep `48 x 3M` follow-up.
- **Deep `48 x 3M` follow-up on top 3 + `(19, 1)` anomaly:**
  - `(D=63, S=1)`: `E = -836.57`, `bt = 25` (`min_bt = 2`), `K = 83`, `sq = 49,367`
  - `(D=46, S=1)`: `E = -857.56`, `bt = 22` (`min_bt = 3`), `K = 83`, `sq = 49,639`
  - `(D=35, S=1)`: `E = -809.39`, `bt = 23` (`min_bt = 5`), `K = 83`, `sq = 47,677`
  - `(D=19, S=1)` (anomaly): `E = -758.57`, `bt = 34` (`min_bt = 4`), `K = 83`, `sq = 47,867`
- Every target orbit stays `> 563` energy units worse than every triggered `K = 26..60` matched plant (`-2,075.07 .. -1,421.52`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Sensitive to Zipfian/natural-language IC (`K = 26..60`, trigger densities `15%..50%`); dense `> 75%` unconditional 3-cycles (`BOUNDARY` stayed at `-901.6`), flat/uniform or homophonic plaintexts (`sq <= 55,000`), `82+1` hidden-card moving 3-cycles, and formal deductive proofs remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_trig_cyc3_sa_scan.py
```
Full 83-orbit table and hashes: `experiments/deck83_trig_cyc3_sa_scan.json`.
