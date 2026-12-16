# N2263. Complete 166-orbit blind initial-deck SA recovery scan for moving-offset `swap(p, p+D)` + `rot(S)`

## Scope & Coordinates
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells; SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Raw zero-based, header-inclusive `[1, end)`.
- **Policy:** Common reset at `raw 1`, **60 repeat-supported weak ties only** (`hold2_offset.ties`), arbitrary active input-position subset.
- **Mechanism (`N2260`/`N2261`):** Emit `deck[p]`, exchange `deck[p]` with `deck[82]`, exchange `deck[p]` with `deck[(p + D) % 82]`, then left-rotate `deck[:82]` by `S`.
- **Orbit coverage:** All `166` canonical `(D, S)` orbits (`S=1, D=1..81`; `S=2, D=1..81`; `S=41, D=1,2`; `S=0, D=1,2`), covering **100% of all `81 x 82 = 6,642` non-trivial moving-offset `(D, S)` pairs** up to unit-scaling isomorphism $u \in \mathbb{Z}_{82}^*$.

## Method & Budget
- Exact $O(1)$-rotation Numba deterministic 9-panel decryptor evaluating `d1 in S_82` against all `1,018` `raw[2, end)` peeled inner tokens (`hold_class.tokens`) and all `60` weak ties.
- Smooth energy: $E(d_1) = 5.0 \cdot \text{bad\_ties} + 1.5 \cdot K_{\text{used}} - 0.022 \cdot \sum_{p=0}^{81} \text{cnt}[p]^2$, with $1/6$ targeted $\pm D$ swaps and $5/6$ random transpositions ($T_0 = 18.0 \to T_1 = 0.04$).
- **Budget:** `24` restarts x `1,000,000` steps per orbit = **`3,984,000,000`** full 9-panel evaluations across all `166` orbits (`1,554.3s`), followed by `48 x 3,000,000` (`432,000,000` more evaluations) deep follow-up on the top 3 lowest-energy orbits (`1,710.3s` total).

## Calibrated Planted & Mismatched Null Controls (`24 x 1M`, identical budget)
| Control | True `(bt, K, sq)` | Best `E` | Best `bt` | Best `K` | Best `sq` | Exact Hits `/ 24` | Runtime |
|---|---|---:|---:|---:|---:|---:|---:|
| `EN_K27_D3_S1` | `(0, 26, 80,056)` | **-1,722.2** | **0** | **26** | **80,056** | 3 / 24 | `9.4s` |
| `FI_K30_D1_S2` | `(0, 28, 81,160)` | **-1,743.5** | **0** | **28** | **81,160** | 14 / 24 | `10.3s` |
| `FI_K41_D13_S1` | `(0, 36, 72,740)` | **-1,546.3** | **0** | **36** | **72,740** | 2 / 24 | `8.8s` |
| `EN_K41_D1_S41` | `(0, 40, 78,592)` | **-1,662.5** | **0** | **42** | **78,432** | 0 / 24 | `9.6s` |
| `ZIPF_K58_D1_S2` | `(0, 58, 69,010)` | **-1,358.4** | **3** | **63** | **66,722** | 0 / 24 | `10.0s` |
| `ZIPF_K60_D3_S1` | `(0, 59, 68,376)` | **-1,415.8** | **0** | **59** | **68,376** | 2 / 24 | `9.4s` |
| `NULL_WRONG_DS1` (`(3,1)->(7,1)`) | `(0, 35, 69,954)` | -446.8 | 25 | 76 | 31,172 | 0 / 24 | `8.9s` |
| `NULL_WRONG_DS2` (`(1,2)->(11,2)`) | `(0, 35, 67,642)` | -333.4 | 34 | 82 | 28,474 | 0 / 24 | `8.1s` |

All 6 matched natural-language / Zipfian plants (`K = 27..60`, `IC ~ 0.066–0.078`) separate from both mismatched-`(D, S)` nulls by **`> 910` energy units** and recover `(bt = 0..3, K <= K_plant + 5)`. (Note from prior tuning pilot: flat uniform `K = 37..41` plants with `sq ~ 26,000–29,000` do **not** trigger this IC-driven funnel.)

## Target Results Across All `166 / 166` Canonical `(D, S)` Orbits
- **Overall distribution (`166` orbits, `3.98B` evals):**
  - Lowest energy `min_best_E`: **`-631.08`** (`D=71, S=1`: `bt=36, K=82, sq=42,458`) — **`727.3` energy units worse** than the weakest matched planted control (`ZIPF_K60` / `ZIPF_K58`).
  - Median `best_E`: **`-506.05`**.
  - Lowest `min_bt` across all `3,984` restarts: **`9`** (on `D=2, S=2`, and `10` on `D=1, S=1`).
  - Lowest `min_K` across all `3,984` restarts: **`78`**.
  - Highest `max_sq` across all `3,984` restarts: **`43,126`**.
- **Top 3 `48 x 3M` deep follow-up (`432M` evals):**
  - `D=71, S=1`: `E = -701.5, bt = 38, K = 81, sq = 46,046` (`min_bt = 28, min_K = 81`)
  - `D=46, S=1`: `E = -603.5, bt = 31, K = 82, sq = 40,066` (`min_bt = 23, min_K = 81`)
  - `D=49, S=2`: `E = -633.3, bt = 43, K = 82, sq = 44,150` (`min_bt = 25, min_K = 81`)

## Interpretation & Boundaries
- **Not a deductive exclusion:** Simulated annealing is heuristic. No orbit among all `166` produced a Zipfian / natural-language key or satisfied all 60 weak ties (`min_bt = 9, min_K = 78`), despite 6/6 matched planted natural-language / Zipfian keys (`K = 27..60`, English, Finnish, Zipfian) separating by `> 910` energy units under the identical budget.
- **Open possibilities not refuted by this scan:**
  - Low-IC / near-uniform / homophonic plaintexts (`sq <= 35,000`), where the IC funnel vanishes.
  - Alternative operation orderings (e.g., `swap(p, p+D)` **after** `rot(S)`, or input-dependent rotation, or multiple swaps/triggers).
  - Exact formal lower bounds on `K_min(D, S)` for `D != 0, 41` remain open.

## Reproduction
```
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_offset_sa_scan.py
```
Full per-orbit results and digests are recorded in `experiments/hold2_offset_sa_scan.json`.
