# N2267. Full-82 exact weak-policy bounds for arbitrary-trigger opposite-slot swaps across all $3.97 \times 10^{26}$ trigger subsets and all $K \le 82$

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No language, alphabet-layout, class,
or extra alignment assumptions.

## Model & scope

Every step `i >= 1` reads `c = deck[p]` for an arbitrary active input position
`p in H` (`H subset 0..81`, `|H| = K <= 82`), exchanges `deck[p]` with the
hidden spare `deck[82]`, applies the opposite-slot swap `swap(p, (p + 41) % 82)`
if and only if `p` belongs to an arbitrary deterministic trigger subset
`T_sub subset H`, and rotates the 82 active slots left by `S in 0..81`:

```python
c = deck[p]
deck[p], deck[82] = deck[82], deck[p]
if p in T_sub:
    q = (p + 41) % 82
    deck[p], deck[q] = deck[q], deck[p]
deck[:82] = deck[S:82] + deck[:S]
```

- `S = 0` and `S = 41` are excluded for all `T_sub` and all `K <= 82` (`N2261`, `N2266`).
- By CRT odd unit scaling in $\mathbb{Z}_{82}^*$, all 40 odd strides `S != 41`
  reduce losslessly to `S = 1` (`s_par = 1`) and all 40 even strides `S != 0`
  reduce losslessly to `S = 2` (`s_par = 0`, via `S = 42` and odd unit `u = 43`).
- Because `T_sub` ranges over all $2^{82} \approx 4.84 \times 10^{24}$ subsets
  of `0..81`, this covers all `82 * 2^82 = 3.97e26` input-triggered `D = 41`
  mechanisms (single-trigger / space-only, arbitrary two-class splits, and
  unconditional `T_sub = H` from `N2262`) at any alphabet size `K <= 82`.

## Controls & results (exact full 82-token, all 8 weak-tie components)

- **Planted recovery controls (4/4 PASS, 0 branches, `0.30–0.32s`):**
  Full 82-token planted $K = 46$ instances at `(S=1, n_trig=1)`,
  `(S=2, n_trig=1)`, `(S=27, n_trig=5)`, and `(S=54, n_trig=20)` all recovered
  exact `K = 46` and exact `n_trig`, and passed independent 1,027-cell raw
  forward encryption replay (including `raw 1` inversion and `S=42 -> S=2`
  odd-unit mapping).

| Query (all 82 tokens, 60 weak ties) | Stride class | Status | Proven lower bound | Witness (1,027 cells verified) | Time |
|---|---|---|---:|---|---:|
| Min trigger count `|T_sub|` (any `K <= 82`) | Odd `S != 41` | `OPTIMAL` | **`|T_sub| >= 1`** | `|T_sub| = 1`, `K = 82` | 32.32s |
| Min trigger count `|T_sub|` (any `K <= 82`) | Even `S != 0` | `OPTIMAL` | **`|T_sub| >= 1`** | `|T_sub| = 1`, `K = 82` | 40.55s |
| Single-trigger `|T_sub| == 1` min `K` | Odd `S != 41` | `FEASIBLE` (120s cap) | **`K >= 62`** (excludes `K <= 61`) | `K = 78`, `|T_sub| = 1` | 130.54s |
| Single-trigger `|T_sub| == 1` min `K` | Even `S != 0` | `FEASIBLE` (120s cap) | **`K >= 60`** (excludes `K <= 59`) | `K = 76`, `|T_sub| = 1` | 129.84s |
| Arbitrary `T_sub subset 0..81` (all $2^{82}$) min `K` | Odd `S != 41` | `FEASIBLE` (120s cap) | **`K >= 50`** (excludes `K <= 49`) | `K = 73`, `|T_sub| = 43` | 126.61s |
| Arbitrary `T_sub subset 0..81` (all $2^{82}$) min `K` | Even `S != 0` | `FEASIBLE` (120s cap) | **`K >= 50`** (excludes `K <= 49`) | `K = 76`, `|T_sub| = 36` | 126.54s |

Every reported witness inverts `raw 1` cleanly using an already-active head
`p_1 in H` and passes an independent 1,027-cell forward encryption replay of
all nine panels `raw[1, end)` plus all 60 weak ties.

## Summary & scope limits

- **Single-trigger (space-only) opposite swaps (`|T_sub| == 1`):** Excluded for
  all `K <= 61` (odd strides — including `26, 29, 37, 41, 52, 58, 60`) and all
  `K <= 59` (even strides — including `26, 29, 37, 41, 52, 58`). At unconstrained
  `K <= 82`, `|T_sub| = 1` is the sharp minimum (contrasting `|T_sub| = 0`,
  excluded at all `K <= 82` by `N2260`).
- **All $82 \times 2^{82}$ arbitrary-trigger opposite swaps (`T_sub subset 0..81`):**
  Universally excluded for all **`K <= 49`** (including `26, 29, 37, 41`).
- Exposed witnesses at `K = 73..82` are compatible numerical encodings only; no
  plaintext or blind prediction is claimed. Intermediate intervals
  (`50 <= K <= 72/75` for arbitrary `T_sub`; `62/60 <= K <= 77/75` for
  `|T_sub| == 1`), non-zero offset `A != 0` triggered opposite swaps at `K >= 42`,
  and non-opposite swaps `D != 41` remain separate.

## Reproduction

```text
uv run --no-project --with ortools python -B experiments/hold2_a0_trig_anyK_exact.py
```

Input, script, witness `deck0`, and planted-key hashes are recorded in `experiments/hold2_a0_trig_anyK_exact.json`.
