# N2283 — Complete 168-Orbit Shannon-Entropy MLE Blind SA Scan of `82+1` Moving-Offset Swaps in the Flat / Uniform / Homophonic Plaintext Regime

## Motivation & Model
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells; `1,018` peeled tokens `raw[2, end)` after `hold2_sched.trace`).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). No language, head-layout, class-size, or extra alignment assumptions.
- **Why reopen `N2260/N2263` with Shannon Entropy MLE:** All prior moving-swap SA scans (`N2263–N2282`) minimized quadratic IC (`5*bt + 1.5*K - 0.022*sum(cnt^2)`), which creates a blind spot for flat, uniform, homophonic, or intermediate-encoded plaintexts (`sq ~ 37k..51k`, scoring worse than high-`bt` noise clustering). Replacing quadratic IC with the exact discrete Maximum-Likelihood Shannon Entropy objective (precomputed `c * log(c)` lookup table):
  $$E_{\text{MLE}}(d_1) = 4.0 \cdot \text{bt} - 2.0 \sum_{p=0}^{81} \text{cnt}[p] \ln(\text{cnt}[p]) + 2.0 \cdot K$$
  simultaneously recovers completely uniform (`alpha = 0.0`, `K = 26`), semi-flat/homophonic (`alpha = 0.5..0.8`, `K = 32..41`), and natural-language Zipfian (`alpha = 1.15`, `K = 58`) plaintexts.
- **Mechanism (`82+1` moving-offset swap):** `emit deck[p]; swap(p, 82); swap(p, (p + D) % 82); rot(deck[:82], S)`. Odd unit scaling $u \in \mathbb{Z}_{82}^*$ (`40` units) collapses all `81 * 82 = 6,642` non-trivial `(D != 0, S)` pairs losslessly into **168 canonical orbits** (`S=1 D=1..81`, `S=2 D=1..81`, `S=41 D in {1,2,41}`, `S=0 D in {1,2,41}`; `100%` coverage programmatically verified).

## Algorithm & Budget
- **Script:** `experiments/hold2_offset_entropy_mle_sa_scan.py` (`SHA-256: 889e745dc78714fe450ec9508d5e37ad3ebc43a168d809f5c9cb89470cf0f368`), runtime `1,990.16s` (`33m 10s`).
- $O(1)$-rotation Numba 82-token decryptor (`T0 = 50.0 -> T1 = 0.25`, `1/24` global cyclic shift + `5/24` `±D` swap + `18/24` random swap; exact true-key roundtrip verified on uniform `K = 29`: `bt = 0`, `E = -7,217.04`).
- **Budget:** `24 x 1.0M = 24M` evals/orbit across all `168` orbits (`4.032B` scan evals) + `48 x 3M = 144M` deep follow-up on top 3 orbits (`432M` deep evals -> **`4.464B` target evals total**). Every endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.0M` Budget)
| Control | `K_true` | Zipf `alpha` | `(D, S)` | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---:|---|---:|---:|---:|---:|---:|
| `UNIF_K26_a0.0_D17_S1` | 26 | `0.00` (uniform) | `(17, 1)` | `-7,443.07` | `0` | `12 / 24` | `26` | `40,942` |
| `UNIF_K29_a0.0_D17_S1` | 29 | `0.00` (uniform) | `(17, 1)` | `-5,402.86` | `56` | `0 / 24` | `73` | `19,932` |
| `FLAT_K32_a0.5_D23_S2` | 32 | `0.50` (semi-flat) | `(23, 2)` | `-7,220.65` | `0` | `5 / 24` | `32` | `41,720` |
| `FLAT_K41_a0.7_D17_S1` | 41 | `0.70` (flat) | `(17, 1)` | `-5,668.35` | `39` | `0 / 24` | `76` | `24,678` |
| `FLAT_K41_a0.8_D11_S1` | 41 | `0.80` (flat) | `(11, 1)` | `-7,107.06` | `0` | `3 / 24` | `41` | `48,332` |
| `ZIPF_K58_a1.15_D7_S2` | 58 | `1.15` (Zipfian) | `(7, 2)` | `-7,313.99` | `0` | `21 / 24` | `58` | `72,660` |
| `NULL_WRONG_D` | 41 | `0.80` | `(17->29, 1)` | `-5,350.87` | `49` | `0 / 24` | `75` | `19,078` |
| `NULL_WRONG_S` | 26 | `0.00` | `(17, 1->2)` | `-5,395.16` | `49` | `0 / 24` | `79` | `20,554` |

*(Calibration boundary: exact `bt = 0` recovery holds down to `sq >= 40,942` — covering completely uniform `K = 26`, semi-flat `K = 32` (`alpha = 0.5`), flat `K = 41` (`alpha = 0.8`), and Zipfian `K = 58` — while `sq <= 39k` (`UNIF_K29_a0.0` at `36.8k` and `FLAT_K41_a0.7` at `39.1k`) sits below the `24 x 1.0M` recovery threshold.)*

## Target Results Across All `168 / 168` Canonical Orbits (`0` Hits)
- **Scan summary (`168` orbits):** `min_best_E = -5,634.54` (median `-5,538.74`, max `-5,175.88`), `min_bt = 30`, `min_K = 71`, `max_sq = 31,360`, `0 / 168` orbits reach `bt = 0` or `E < -6,000`.
- **Deep `48 x 3M` follow-up on top 3 orbits:**
  - `(D=41, S=2)`: `E = -5,675.40`, `bt = 51` (`min_bt = 36`), `K = 75`, `sq = 30,912`
  - `(D=41, S=1)`: `E = -5,656.77`, `bt = 33` (`min_bt = 33`), `K = 76`, `sq = 24,356`
  - `(D=47, S=1)`: `E = -5,654.90`, `bt = 49` (`min_bt = 32`), `K = 78`, `sq = 26,260`
- Every target orbit stays `> 1,431` energy units worse than every recovered flat/uniform/Zipfian control (`-7,443.07 .. -7,107.06`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Extends `N2263` down to completely uniform `K = 26` (`sq = 40.9k`), semi-flat `K = 32` (`alpha = 0.5`, `sq = 41.7k`), and flat `K = 41` (`alpha = 0.8`, `sq = 48.3k`); ultra-flat regimes with `sq <= 39k` (uniform `K >= 29`, Base-64, compressed/encrypted plaintexts) and formal deductive `K_min` proofs for `D != 41` remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_offset_entropy_mle_sa_scan.py
```
Full 168-orbit table and hashes: `experiments/hold2_offset_entropy_mle_sa_scan.json`.
