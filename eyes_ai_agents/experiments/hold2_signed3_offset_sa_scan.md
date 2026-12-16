# N2278 — Complete 88-Orbit Blind SA Recovery Scan for `82+1` Signed 3-Class Moving Swaps (`{-D, 0, +D}` + Rotation)

## Model & Exact Symmetry Collapse
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive `raw[1, end)` (`1,027` body cells; `1,018` peeled tokens `raw[2, end)` after `hold2_sched.trace`).
- **Alignment policy:** Common `raw 1` reset, strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). No language, head-layout, class-size, or extra alignment assumptions.
- **Mechanism (`82 active + 1 hidden card`, $6,642 \times 3^{82} \approx 7.72 \times 10^{42}$ ciphers):**
  ```python
  c = deck[p]
  deck[p], deck[82] = deck[82], deck[p]
  if cls3[p] == 1:
      deck[p], deck[(p + D) % 82] = deck[(p + D) % 82], deck[p]
  elif cls3[p] == 2:
      deck[p], deck[(p - D) % 82] = deck[(p - D) % 82], deck[p]
  deck[:82] = deck[S:82] + deck[:S]
  ```
  Generalizes `N2263` (constant `+D`), `N2268` (single trigger), and `N2269` (two-class `{0, +D}`) by adding arbitrary bidirectional / signed swaps `{-D, 0, +D}` (including pure `±D` bidirectional swaps where every active letter swaps either left or right).
- **Lossless symmetry reduction (`88` canonical orbits):** Swapping class `1 <-> 2` identifies `D` with `(82 - D) % 82`, and odd unit scaling $u \in \mathbb{Z}_{82}^*$ (`40` units) collapses all `81 * 82 = 6,642` non-trivial `(D != 0, S)` pairs $\times 3^{82}$ class masks into exactly **88 canonical orbits**:
  - `S = 1, D = 1..41` (`41` orbits -> `3,240` pairs)
  - `S = 2, D = 1..41` (`41` orbits -> `3,240` pairs)
  - `S = 41, D in {1, 2, 41}` (`3` orbits -> `81` pairs)
  - `S = 0, D in {1, 2, 41}` (`3` orbits -> `81` pairs)
  Programmatically verified to cover `6,642 / 6,642` (`100.00%`) of all non-trivial pairs.

## Algorithm & Budget
- **Script:** `experiments/hold2_signed3_offset_sa_scan.py` (`SHA-256: 03526db073695968af29c9675c43a18c99b556e78bb4b5eb2de627d245ce7d97`), runtime `1,426.82s` (`23m 47s`).
- Exact $O(1)$-rotation Numba 82-token decryptor jointly optimizing `d1[0..81]` and `cls3[0..81]` minimizing $E = 5.0 \cdot \text{bt} + 1.5 \cdot K - 0.022 \sum \text{cnt}[p]^2$ (with `1/24` global cyclic shift, `4/24` `±D` swap, `10/24` random swap, `9/24` `cls3` mutation).
- **Budget:** `24 x 1.5M = 36M` evals per orbit (`3.168B` scan evals across all 88 orbits) + `48 x 3M = 144M` deep follow-up on the top 3 orbits (`432M` deep evals -> **`3.600B` target evals total**). Every reported endpoint passed an independent re-evaluation assertion.

## Calibrated Controls (Identical `24 x 1.5M` Budget)
| Control | `K_true` | `(D, S)` | Profile | `best_E` | `best_bt` | `bt=0` hits | `best_K` | `best_sq` |
|---|---:|---|---|---:|---:|---:|---:|---:|
| `PLANT_K30_D17_S1_BAL` | 30 | `(17, 1)` | balanced | `-2,338.57` | `0` | `22 / 24` | `30` | `108,344` |
| `PLANT_K41_D17_S1_BAL` | 41 | `(17, 1)` | balanced | `-1,782.19` | `0` | `9 / 24` | `41` | `83,804` |
| `PLANT_K41_D23_S2_PM` | 41 | `(23, 2)` | `±D` only | `-1,941.34` | `0` | `2 / 24` | `41` | `91,038` |
| `PLANT_K41_D9_S1_SPARSE` | 41 | `(9, 1)` | sparse | `-1,804.94` | `0` | `24 / 24` | `41` | `84,838` |
| `PLANT_K58_D11_S1_BAL` | 58 | `(11, 1)` | balanced | `-1,188.19` | `11` | `0 / 24` | `74` | `61,554` |
| `PLANT_K60_D31_S2_BAL` | 60 | `(31, 2)` | balanced | `-1,452.20` | `5` (`min_bt=1`) | `0 / 24` | `68` | `71,782` |
| `NULL_WRONG_D` | 41 | `(17->29, 1)` | balanced | `-620.44` | `45` | `0 / 24` | `82` | `44,020` |
| `NULL_WRONG_S` | 41 | `(17, 1->2)` | balanced | `-610.07` | `35` | `0 / 24` | `82` | `41,276` |

## Target Results Across All `88 / 88` Canonical Orbits (`0` Hits)
- **Scan summary (`88` orbits):** `min_best_E = -823.66` (median `-696.14`, max `-72.38`), `min_bt = 9`, `min_K = 77`, `max_sq = 53,030`, `0 / 88` orbits reach `bt = 0` or `E < -900`.
- **Deep `48 x 3M` follow-up on top 3 orbits:**
  - `(D=37, S=1)`: `E = -823.98`, `bt = 34` (`min_bt = 28`), `K = 82`, `sq = 50,772`
  - `(D=31, S=1)`: `E = -819.31`, `bt = 28` (`min_bt = 26`), `K = 82`, `sq = 49,196`
  - `(D=22, S=1)`: `E = -806.28`, `bt = 33` (`min_bt = 22`), `K = 82`, `sq = 49,740`
- Every target orbit remains `> 958` energy units worse than every `K <= 41` matched plant (`-2,338.57 .. -1,782.19`) and `> 364` energy units worse than the weakest `K = 58` partial-recovery plant (`-1,188.19`).

## Limits & Scope
- Calibrated heuristic recovery scan, **NOT** a formal deductive exclusion.
- Exact `bt = 0` recovery is verified across all `4/4` `K = 30..41` plants and strong separation (`E <= -1,188`) across `K = 58..60`; flat/uniform or homophonic plaintexts (`sq <= 55,000`), unequal 2-offset swaps `{+D1, +D2}` with `D2 != -D1`, raw-83 signed 3-class swaps (no hidden card), and formal deductive `K_min` proofs for `D != 41` remain open.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/hold2_signed3_offset_sa_scan.py
```
Full orbit table and hashes: `experiments/hold2_signed3_offset_sa_scan.json`.
