# N2262. Exact global alphabet optima `K = 71` (odd stride) and `K = 72` (even stride) for `D = 41`

## Scope & Coordinates
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells; SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Raw zero-based, header-inclusive `[1, end)`.
- **Policy:** Common reset at `raw 1`, **60 repeat-supported weak ties only** (`hold2_offset.ties`), arbitrary active input-position subset (no language, class, layout, or extra alignment assumptions).
- **Mechanism (`N2260`/`N2261`):** Emit `deck[p]`, exchange `deck[p]` with `deck[82]`, exchange `deck[p]` with `deck[(p + 41) % 82]`, then left-rotate `deck[:82]` by `S`.

## Method
`N2261` proved `K >= 56` by modeling only the single 20-token weak-tie component (`hold2_flip.py`) and left `K >= 56` open without a witness. Because `D = 41` preserves every inner token's co-rotating residue modulo `41` across all nine panels, `experiments/hold2_flip_full82.py` models **all 82 inner tokens and all 8 non-trivial weak-tie components** (sizes `[20, 9, 6, 2, 2, 2, 2, 2]` plus `37` singletons) simultaneously:
- Exact partition of all `82` tokens into `41` opposite-partner pairs (`sum_x ind[x, r] == 2`), opposite initial parities (`side[x] + side[y] == 1`), exact partner visit-parity accumulation over all `1,018` `raw[2, end)` reads, and all `60` weak ties.
- Unit multiplication $u \in \mathbb{Z}_{82}^*$ (always odd) fixes $D = 41$, preserves $S \bmod 2$, and maps all `40` odd strides ($S \neq 41$) to $S = 1$ and all `40` even strides ($S \neq 0$) to $S = 2$. (`S = 0` and `S = 41` were already excluded at any `K` in `N2261`.)
- Because step `raw 1` (`66`) is invertible for any chosen head `p_1`, setting `p_1` to any already-used head from `raw[2, end)` yields a full 83-card initial deck `deck0` that is **necessary and sufficient** for exact 1,027-cell forward encryption replay.

## Planted Controls (`4/4 PASS`, pinned + blind recovery)
Four physical `K = 46` planted keys (`S in {1, 2, 27, 54}`) were tested in both pinned and blind minimization modes; all four recovered `K = 46` in `0.78–0.90s` and passed independent 1,027-cell raw forward encryption replay (`hold2_flip_full82.json`).

## Exact Results (`OPTIMAL` + Verified 1,027-Cell Forward Replay)
| Stride Class | Canonical / Checked `S` | Status | Proven Lower Bound | Exact Witness `K_opt` | 1,027-Cell Forward Replay + 60 Ties | Runtime | `deck0` SHA-256 |
|---|---|---|---:|---:|---|---:|---|
| All `40` odd strides ($S \neq 41$) | `S = 1` | **OPTIMAL** | **71** | **71** | **PASS** | `13.15s` | `2a0746e085e6...` |
| Direct non-canonical check | `S = 27` | **OPTIMAL** | **71** | **71** | **PASS** | `13.45s` | `87aa6d649f27...` |
| All `40` even strides ($S \neq 0$) | `S = 2` | **OPTIMAL** | **72** | **72** | **PASS** | `13.62s` | `3da3137e36c3...` |
| Direct non-canonical check | `S = 54` | **OPTIMAL** | **72** | **72** | **PASS** | `13.39s` | `8c2dd323f68b...` |

## Conclusions & Boundaries
- **Exact complete resolution of `D = 41` across all 82 strides under the 60 weak ties:**
  - `S = 0, 41`: impossible at any `K` (`N2261`).
  - All `40` odd strides: **`K <= 70` excluded**, **`K = 71` sharp and physically realizable** (witness re-encrypts all `1,027` body cells).
  - All `40` even strides: **`K <= 71` excluded**, **`K = 72` sharp and physically realizable** (witness re-encrypts all `1,027` body cells).
- This excludes `D = 41` for every standard alphabet through `K = 70` (including `41`, `52`, `58`, `60`, `62`, and `68`), while leaving `K >= 71` (`72` for even `S`) strictly compatible (witnesses are exposed numerical encodings only, not plaintext claims).
- Moving offsets `D != 0, 41` with nonzero stride remain separate.

## Reproduction
```
uv.exe run --offline --no-project --with ortools python -B experiments/hold2_flip_full82.py
```
Digests, witnesses, and planted key hashes are recorded in `experiments/hold2_flip_full82.json`.
