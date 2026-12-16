# N2281 — Complete 42-Orbit Blind SA Recovery Scan for Raw-83 (NO Hidden Card) Signed 3-Class Moving Swaps (`{-D, 0, +D}` + Rotation)

## Model & Exact Symmetry Collapse
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). **NO hidden card**, no language, head-layout, class-size, or extra alignment assumptions.
- **Mechanism (raw 83-card deck, $6,806 \times 3^{83} \approx 2.72 \times 10^{43}$ ciphers):**
  ```python
  c = deck[p]
  if cls3[p] == 1:
      deck[p], deck[(p + D) % 83] = deck[(p + D) % 83], deck[p]
  elif cls3[p] == 2:
      deck[p], deck[(p - D) % 83] = deck[(p - D) % 83], deck[p]
  deck[:] = deck[S:] + deck[:S]
  ```
  Generalizes `N2272` (constant `+D`) and `N2274` (two-class `{0, +D}`) on raw 83-card decks by adding arbitrary bidirectional / signed swaps `{-D, 0, +D}` (including pure `±D` bidirectional guarded Naugam-83).
- **Lossless symmetry reduction (`42` canonical orbits):** Because `83` is prime, swapping class `1 <-> 2` identifies `D` with `(83 - D) % 83`, and unit scaling $u \in \mathbb{Z}_{83}^*$ (`82` units) collapses all `82 * 83 = 6,806` non-trivial `(D != 0, S)` pairs $\times 3^{83}$ class masks into exactly **42 canonical orbits**:
  - `S = 1, D = 1..41` (`41` orbits -> `6,724` pairs)
  - `S = 0, D = 1` (`1` orbit -> `82` pairs)
  Programmatically verified to cover `6,806 / 6,806` (`100.00%`) of all non-trivial pairs.

## Algorithm & Budget
- **Script:** `experiments/deck83_signed3_offset_sa_scan.py` (`SHA-256: f2700240338ce12ea853f7ce4ca3086773887efb669368d6121e67d1ddf979f8`), runtime `912.45s` (`15m 12s`).
- Exact $O(1)$-rotation Numba 83-card raw decryptor jointly optimizing `d0[0..82]` and `cls3[0..82]` minimizing $E = 5.0 \cdot \text{bt} + 1.5 \cdot K - 0.022 \sum \text{cnt}[p]^2$ (verified exact roundtrip on planted key: `bt = 0`, `K = 41`).
- **Budget:** `24 x 1.5M = 36M` evals/orbit across all `42` orbits (`1.512B` scan evals) + `48 x 3M = 144M` deep follow-up on the top 3 orbits (`432M` deep evals -> **`1.944B` target evals total**). Every reported endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.5M` Budget — `6 / 6` Exact `bt = 0` Recovery!)
| Control | `K_true` | `(D, S)` | Profile | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---|---|---:|---:|---:|---:|---:|
| `PLANT_K26_D17_S1_BAL` | 26 | `(17, 1)` | balanced | `-2,406.54` | `0` | `22 / 24` | `26` | `111,161` |
| `PLANT_K41_D17_S1_BAL` | 41 | `(17, 1)` | balanced | `-2,241.57` | `0` | `21 / 24` | `41` | `104,685` |
| `PLANT_K41_D23_S1_PM` | 41 | `(23, 1)` | `±D` only | `-2,070.49` | `0` | `4 / 24` | `43` | `97,045` |
| `PLANT_K41_D9_S1_SPARSE` | 41 | `(9, 1)` | sparse | `-2,010.83` | `0` | `16 / 24` | `41` | `94,197` |
| `PLANT_K58_D11_S1_BAL` | 58 | `(11, 1)` | balanced | `-1,737.35` | `0` | `7 / 24` | `57` | `82,857` |
| `PLANT_K60_D31_S1_BAL` | 60 | `(31, 1)` | balanced | `-1,718.35` | `0` | `5 / 24` | `57` | `81,993` |
| `NULL_WRONG_D` | 41 | `(17->29, 1)` | balanced | `-675.59` | `45` | `0 / 24` | `82` | `46,527` |
| `NULL_WRONG_S0` | 41 | `(17->1, 1->0)` | balanced | `-154.43` | `21` | `0 / 24` | `80` | `17,247` |

## Target Results Across All `42 / 42` Canonical Orbits (`0` Hits)
- **Scan summary (`42` orbits):** `min_best_E = -943.42` (median `-856.23`, max `-203.38`), `min_bt = 2`, `min_K = 79`, `max_sq = 57,353`, `0 / 42` orbits reach `bt = 0` or `E < -950`.
- **Deep `48 x 3M` follow-up on top 3 orbits:**
  - `(D=27, S=1)`: `E = -939.20`, `bt = 37` (`min_bt = 15`), `K = 83`, `sq = 56,759`
  - `(D=34, S=1)`: `E = -958.81`, `bt = 31` (`min_bt = 14`), `K = 83`, `sq = 56,287`
  - `(D=20, S=1)`: `E = -946.92`, `bt = 33` (`min_bt = 8`), `K = 83`, `sq = 56,201`
- Every target orbit remains `> 759` energy units worse than even the weakest `K = 60` matched plant (`-1,718.35`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Exact `bt = 0` recovery verified across all `6/6` matched Zipfian plants (`K = 26..60`); flat/uniform or homophonic plaintexts (`sq <= 58,000`), unequal 2-offset swaps `{+D1, +D2}` with `D2 != -D1`, and formal deductive `K_min` proofs on raw 83-card decks remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_signed3_offset_sa_scan.py
```
Full orbit table and hashes: `experiments/deck83_signed3_offset_sa_scan.json`.
