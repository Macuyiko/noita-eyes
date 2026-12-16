# N2264. Swapped-order post-rotation opposite swap (`rot(S)` then `swap(p, p+41)`): exact bounds `K >= 57` (odd stride) and `K >= 56` (even stride) with 1,027-cell physical witnesses

## Scope & Coordinates
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells; SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Raw zero-based, header-inclusive `[1, end)`.
- **Policy:** Common reset at `raw 1`, **60 repeat-supported weak ties only** (`hold2_offset.ties`), arbitrary active input-position subset (no language, class, layout, or extra alignment assumptions).
- **Mechanism:** Identical to `N2261`/`N2262` except rotating **before** the opposite swap:
  1. Emit `c = deck[p]`
  2. Swap `deck[p], deck[82]`
  3. Rotate `deck[:82]` left by `S`
  4. Swap `deck[p], deck[(p + 41) % 82]`

## Algebra & Symmetry
- `S = 0` reduces identically to `N2261` `S = 0` (excluded at any `K`).
- `S = 41` preserves every opposite pair modulo `41`, so the `N2261` three-token weak-tie chain excludes `S = 41` at any `K`.
- Unit scaling $u \in \mathbb{Z}_{82}^*$ (always odd) fixes $D = 41$, preserves $S \bmod 2$, and maps all `40` odd strides ($S \neq 41$) to $S = 1$ and all `40` even strides ($S \neq 0$) to $S = 2$.
- In scaled co-rotating coordinates, each inner token `x` retains a constant residue `R[x] mod 41`, while reading `x` flips the opposite pair sitting at residue `(R[x] + 1) mod 41`. Hence `x`'s parity at `(k, i)` depends on the prior visit parity of the two tokens `y` with `R[y] == (R[x] - 1) mod 41`.

## Planted Controls (`4/4 PASS`, pinned + blind recovery)
Four physical `K = 46` planted keys (`S in {1, 2, 27, 54}`) passed both pinned and blind full-82 recovery in `0.61–0.88s`, recovering `K = 46` and passing independent 1,027-cell raw forward encryption replay (`hold2_postrot_flip_exact.json`).

## Exact Results (`16`-worker CP-SAT)
| Model | Stride Class | Status | Proven Lower Bound | Witness `K` | 1,027-Cell Forward Replay + 60 Ties | Runtime |
|---|---|---|---:|---:|---|---:|
| 20-token component (`X` alone) | All `40` odd strides ($S \neq 41$) | **OPTIMAL** | **49** | — | — | `15.97s` |
| 20-token component (`X` alone) | All `40` even strides ($S \neq 0$) | **OPTIMAL** | **48** | — | — | `6.88s` |
| Full 82-token exact physical model | All `40` odd strides ($S \neq 41$) | `FEASIBLE` (`120s` cap) | **57** | **73** | **PASS** (`deck0`: `c82e9e2a...`) | `122.45s` |
| Full 82-token exact physical model | All `40` even strides ($S \neq 0$) | `FEASIBLE` (`120s` cap) | **56** | **74** | **PASS** (`deck0`: `8aff88d1...`) | `122.68s` |

## Conclusions & Boundaries
- Under the 60 weak ties alone, post-rotation opposite swap (`rot(S) -> swap(p, p+41)`) is **excluded for all `K <= 56` (odd strides) and `K <= 55` (even strides)** — ruling out `26`, `29`, `37`, `41`, and `52` across all `82` strides — and is **physically realizable at `K = 73` (odd) / `K = 74` (even)** (compatible numerical encodings only, not plaintext claims).
- The intermediate interval `57 <= K <= 72` (odd) / `56 <= K <= 73` (even) remains open (timed out at `120s` CP-SAT cap), and post-rotation `D != 41` remains separate.

## Reproduction
```
uv.exe run --offline --no-project --with ortools python -B experiments/hold2_postrot_flip_exact.py
```
Digests, witnesses, and planted key hashes are recorded in `experiments/hold2_postrot_flip_exact.json`.
