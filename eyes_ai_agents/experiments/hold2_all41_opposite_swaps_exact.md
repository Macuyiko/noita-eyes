# N2265. Universal exact weak-policy bound `K >= 46` across ALL 3,362 relative opposite-slot swaps (`swap(p + A, p + A + 41)` + `rot(S)`)

## Scope & Coordinates
- **Corpus:** Full `data/corpus.json` (`1,036` symbols, `1,027` body cells; SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`; previously exposed). Raw zero-based, header-inclusive `[1, end)`.
- **Policy:** Common reset at `raw 1`, **60 repeat-supported weak ties only** (`hold2_offset.ties`), arbitrary active input-position subset (no language, class, layout, or extra alignment assumptions).
- **Mechanism family (all `41 x 82 = 3,362` `(A, S)` pairs):**
  1. Emit `c = deck[p]`
  2. Swap `deck[p], deck[82]`
  3. Swap `deck[(p + A) % 82], deck[(p + A + 41) % 82]` for any `A in 0..40`
  4. Left-rotate `deck[:82]` by any `S in 0..81`

## Exact Symmetry Reduction
- **`S = 0` or `S = 41` (`82` pairs):** Every inner token stays inside its fixed opposite pair mod `41`; the `N2261` three-token weak-tie chain (`W1[41], E2[46], W1[71]` -> tokens `44, 49, 46`) excludes all `41` offsets `A` at both `S = 0` and `S = 41` for any `K <= 82`.
- **`S != 0, 41` (`3,280` pairs):** Odd unit scaling $u \equiv S^{-1} \pmod{41}$ in $\mathbb{Z}_{82}^*$ fixes $D = 41$, preserves `s_par = S mod 2`, normalizes `S -> 1` (odd) or `2` (even), and maps `A -> a = (A * u) mod 41 in 0..40`. Reading a token at scaled residue `R[y]` flips the opposite pair at `(R[y] + a) mod 41`.
  - `a = 0` reproduces `N2261`/`N2262` (`swap(p, p+41) -> rot(S)`).
  - `a = 1` reproduces `N2264` (`rot(S) -> swap(p, p+41)`).
  - `a = 2..40` covers all `39` remaining relative opposite-swap offsets.
- Thus all `3,280` surviving `(A, S)` pairs reduce without loss to **82 canonical `(a, s_par)` cases**.

## Planted Controls (`4/4 PASS`, 20-comp + full-82 1,027-cell forward replay)
Four `K = 46` physical planted keys spanning `(a, S) in {(0, 1), (1, 2), (7, 1), (23, 2)}` passed both 20-component optimization (`opt = 46`) and full 82-token recovery (`K = 46`, verified 1,027-cell forward replay) in `0.79–0.93s` each (`hold2_all41_opposite_swaps_exact.json`).

## Exhaustive Exact Results (`963.3s` total)
- **Stage 1 — Exact 20-token component CP-SAT across all `82 / 82` canonical `(a, s_par)` cases (`590.6s`, `90s` cap each):**
  - **`75 / 82` proven `OPTIMAL`**; all `7` remaining `FEASIBLE` cases proved `lb in 45..47`.
  - Lower-bound histogram across all `82` cases:
    `45: 2` (`a = 37, s_par = 0, 1`), `46: 6`, `47: 11`, `48: 13`, `49: 15`, `50: 6`, `51: 10`, `52: 5`, `53: 4`, `54: 6`, `55: 1`, `56: 2`, `57: 1` (max `lb = 57` at `a = 36, s_par = 1`).
- **Stage 2 — Full 82-token exact CP-SAT tightening on the 4 lowest-`lb` cases (`90s` cap each, `16` workers):**
  | Canonical Case | 20-Comp `lb` | Full-82 Proven `lb` | Verified 1,027-Cell Witness `K` | Runtime |
  |---|---:|---:|---:|---:|
  | `a = 37, s_par = 1` (`S = 1`) | 45 | **49** | 75 (`replay = True`) | `92.4s` |
  | `a = 37, s_par = 0` (`S = 2`) | 45 | **48** | 76 (`replay = True`) | `93.3s` |
  | `a = 4, s_par = 0` (`S = 2`) | 46 | **50** | 75 (`replay = True`) | `93.3s` |
  | `a = 7, s_par = 0` (`S = 2`) | 46 | **50** | 74 (`replay = True`) | `93.6s` |

## Universal Theorem & Boundaries
- Combining Stage 1 (`lb >= 46` on all `80` cases with `a != 37`) and Stage 2 (`lb >= 48/49` on both `a = 37` cases) with `N2261` (`S = 0, 41` impossible):
  - **Every single one of all `3,362 / 3,362` relative opposite-slot swap ciphers (`A in 0..40, S in 0..81`) requires at least `K >= 46` distinct input positions under the 60 weak ties alone.**
  - Unconditionally excludes `K <= 45` (including `26`, `29`, `37`, and `41` — the 41-char Finnish alphabet) across the entire family.
- Four verified 1,027-cell physical replay witnesses at `K = 74..76` show the family remains compatible at large `K` (exposed numerical encodings only, not plaintext claims); intermediate intervals (`46 <= K <= 73` depending on `a`) and non-opposite swaps (`D != 41`) remain open.

## Reproduction
```
uv.exe run --offline --no-project --with ortools python -B experiments/hold2_all41_opposite_swaps_exact.py
```
Full 82-case results, witnesses, and digests are recorded in `experiments/hold2_all41_opposite_swaps_exact.json`.
