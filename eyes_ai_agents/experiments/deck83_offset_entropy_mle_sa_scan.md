# N2284 — Complete 83-Orbit Shannon-Entropy MLE Blind SA Scan of Raw-83 (NO Hidden Card) Moving-Offset Swaps in the Flat / Uniform / Homophonic Plaintext Regime

## Motivation & Model
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). **NO hidden card**, no language, head-layout, class-size, or extra alignment assumptions.
- **Model & exact symmetry collapse:** `emit deck[p]; swap(p, (p + D) % 83); rot(deck[:83], S)`. Because `83` is prime, unit scaling $u \in \mathbb{Z}_{83}^*$ (`82` units) collapses all `82 * 83 = 6,806` non-trivial `(D != 0, S)` pairs losslessly into **83 canonical orbits**: `(D=1..82, S=1)` plus `(1, 0)` (`100.00%` coverage programmatically verified).
- **Objective (reopening `N2272` in the flat/uniform/homophonic plaintext regime):** Discrete Maximum-Likelihood Shannon Entropy:
  $$E_{\text{MLE}}(d_0) = 4.0 \cdot \text{bt} - 2.0 \sum_{p=0}^{82} \text{cnt}[p] \ln(\text{cnt}[p]) + 2.0 \cdot K$$

## Algorithm & Budget
- **Script:** `experiments/deck83_offset_entropy_mle_sa_scan.py` (`SHA-256: 287ddbe99614d63be8f01d8c574333776455cb01ba737b1687f4a1a5ca10f8be`), runtime `1,509.36s` (`25m 09s`).
- $O(1)$-rotation Numba raw-83 decryptor (`T0 = 50.0 -> T1 = 0.25`, `1/24` global cyclic shift + `5/24` `±D` swap + `18/24` random swap; exact true-key roundtrip on uniform `K = 29` verified: `bt = 0`, `E = -7,296.74`).
- **Budget:** `24 x 1.5M = 36M` evals/orbit across all `83` orbits (`2.988B` scan evals) + `48 x 3M = 144M` deep follow-up on top 3 orbits (`432M` deep evals -> **`3.420B` target evals total**). Every endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.5M` Budget — `5 / 6` Exact `bt = 0`, Down to Uniform `K = 29` Finnish!)
| Control | `K_true` | Zipf `alpha` | `(D, S)` | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| `UNIF_K26_a0.0_D17_S1` | 26 | `0.00` (uniform) | `(17, 1)` | `-7,538.58` | `0` | `7 / 24` | `26` | `42,131` |
| `UNIF_K29_a0.0_D17_S1` | 29 | `0.00` (uniform Finnish) | `(17, 1)` | `-7,297.99` | `0` | `1 / 24` | `29` | `37,389` |
| `FLAT_K32_a0.5_D23_S1` | 32 | `0.50` (semi-flat) | `(23, 1)` | `-7,258.18` | `0` | `1 / 24` | `32` | `40,605` |
| `FLAT_K41_a0.7_D17_S1` | 41 | `0.70` (flat boundary) | `(17, 1)` | `-6,058.40` | `27` | `0 / 24` | `73` | `29,605` |
| `FLAT_K41_a0.8_D11_S1` | 41 | `0.80` (flat) | `(11, 1)` | `-7,254.53` | `0` | `19 / 24` | `41` | `52,303` |
| `ZIPF_K58_a1.15_D7_S1` | 58 | `1.15` (Zipfian) | `(7, 1)` | `-7,588.90` | `0` | `14 / 24` | `58` | `88,873` |
| `NULL_WRONG_D` | 41 | `0.80` | `(17->29, 1)` | `-5,393.69` | `51` | `0 / 24` | `77` | `20,497` |
| `NULL_WRONG_S0` | 26 | `0.00` | `(17->1, 1->0)` | `-5,315.95` | `57` | `0 / 24` | `78` | `18,465` |

## Target Results Across All `83 / 83` Canonical Orbits (`0` Hits)
- **Scan summary (`83` orbits):** `min_best_E = -5,761.69` (median `-5,665.60`, max `-5,469.04`), `min_bt = 19`, `min_K = 71`, `max_sq = 38,089`, `0 / 83` orbits reach `bt = 0` or `E < -6,000`.
- **Deep `48 x 3M` follow-up on top 3 orbits:**
  - `(D=79, S=1)`: `E = -5,757.20`, `bt = 39` (`min_bt = 23`), `K = 80`, `sq = 38,807`
  - `(D=66, S=1)`: `E = -5,722.69`, `bt = 40` (`min_bt = 30`), `K = 75`, `sq = 27,099`
  - `(D=33, S=1)`: `E = -5,762.83`, `bt = 37` (`min_bt = 25`), `K = 75`, `sq = 31,927`
- Every target orbit stays `> 1,491` energy units worse than every one of the `5 / 6` exact-recovery controls (`-7,588.90 .. -7,254.53`, including completely uniform `K = 29` Finnish at `sq = 37,389`) and `> 295` energy units worse than the partial-recovery `FLAT_K41_a0.7` boundary control (`-6,058.40`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Extends `N2272` down to completely uniform `K = 26..29` (`sq >= 37.4k`), semi-flat `K = 32` (`alpha = 0.5`), and flat `K = 41` (`alpha = 0.8`); ultra-flat regimes with `sq <= 35k` (uniform `K >= 32`, Base-64, compressed/encrypted plaintexts) and formal deductive `K_min` proofs on raw 83-card decks remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/deck83_offset_entropy_mle_sa_scan.py
```
Full 83-orbit table and hashes: `experiments/deck83_offset_entropy_mle_sa_scan.json`.
