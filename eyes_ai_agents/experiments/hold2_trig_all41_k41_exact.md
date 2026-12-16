# N2266. Exact weak-policy exclusion of $K \le 41$ across all $7.39 \times 10^{15}$ input-triggered relative opposite-slot swaps

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No language, alphabet-layout, class,
or extra alignment assumptions.

## Model & scope

Every step `i >= 1` reads `c = deck[p]` for an arbitrary active input position
`p in H` (`H subset 0..81`, `|H| = K <= 41`), swaps the read card with the
hidden spare `deck[82]`, optionally swaps the opposite pair at relative offset
`A in 0..40` whenever `p` lies in an arbitrary deterministic trigger subset
`T_sub subset H`, and rotates the 82 active slots left by `S in 0..81`:

```python
c = deck[p]
deck[p], deck[82] = deck[82], deck[p]
if p in T_sub:
    q = (p + A) % 82
    deck[q], deck[(q + 41) % 82] = deck[(q + 41) % 82], deck[q]
deck[:82] = deck[S:82] + deck[:S]
```

This family simultaneously covers **both** operation orderings: applying the
triggered swap **after** rotation (`rot(S)` then `if p in T_sub: swap(p + A', p + A' + 41)`)
is bit-for-bit identical to pre-rotation with `A = (A' + S) % 41` (200/200
randomized state checks pass). Because `T_sub` ranges over all $2^{41}$ subsets
of `H`, this simultaneously covers:
- zero triggers (pure spare + rotation),
- single-trigger / space-only opposite swap (`|T_sub| = 1`),
- two-class / vowel-consonant / digit-triggered splits (any `1 <= |T_sub| <= 40`),
- unconditional relative opposite swaps (`T_sub = H`, strengthening `N2265` at $K \le 41$).

Total distinct mechanisms covered at $K \le 41$: $41 \times 82 \times 2^{41} = 7,393,116,185,165,824$.

## Exact symmetry reduction

1. **`S = 0` or `S = 41` (82 `(A, S)` pairs, any `T_sub`, any `K <= 82`):**
   Every inner card retains its mod-41 residue forever regardless of `A` and
   `T_sub`. Under the 60 weak ties, three connected token components have sizes
   20, 6, and 9 — each exceeding the 2 slots available per mod-41 residue.
   Thus `S in {0, 41}` is excluded for all `A`, all `T_sub`, and all `K <= 82`.
2. **`S != 0, 41` (3,280 `(A, S)` pairs):**
   By the Chinese Remainder Theorem $\mathbb{Z}_{82} \cong \mathbb{Z}_{41} \times \mathbb{Z}_2$,
   scaling active coordinates by the odd unit $u \equiv S^{-1} \pmod{41}$ in
   $\mathbb{Z}_{82}^*$ fixes $D = 41$, preserves $s_{\text{par}} = S \bmod 2$,
   maps $A \mapsto a = (A \cdot u) \bmod 41 \in \{0,\dots,40\}$, and normalizes
   the mod-41 clock step to 1. Because N2260's 20-token weak-tie component hits
   all 41 mod-41 residues on the full trace, $K < 41$ is impossible and $K = 41$
   forces exactly one active parity `used[r] in {0, 1}` per residue `r in 0..40`.
   Thus all $3,280 \times 2^{41}$ remaining ciphers reduce losslessly to **82**
   canonical `(a in 0..40, s_par in {0, 1})` boolean XOR-chain CP-SAT instances.

## Controls & results

- **Planted recovery controls (10/10 PASS, 0 branches each):**
  - 6 Stage-1 (20-component) planted $K = 41$ instances across `a in {0, 1, 2, 7, 23, 37}`,
    odd and even strides `S in {1, 2, 27, 54}`, and trigger counts `n_trig in {1, 3, 5, 10, 20, 35}`:
    all `6/6` recovered `OPTIMAL` with exact trigger count in `0.06–0.09s`.
  - 4 Stage-2 (full 82-token) planted $K = 41$ instances at the hardest offsets
    `(a=37, S=1, n_trig=5)`, `(a=37, S=2, n_trig=1)`, `(a=4, S=54, n_trig=15)`,
    `(a=37, S=27, n_trig=25)`: all `4/4` recovered `OPTIMAL` with exact trigger
    count in `0.20–0.26s`.
- **Stage 1 (20-component CP-SAT, 4-clause binary XOR chains, `50s` cap, 4x6 workers):**
  **`78 / 82` PROVED `INFEASIBLE`**, `1` 20-component relaxation `OPTIMAL`
  (`(a=37, s_par=1)`, `34.94s`), and `3` `UNKNOWN` (`(4, 0)`, `(7, 0)`, `(37, 0)`).
- **Stage 2 (exact full 82-token all-components CP-SAT, `120s` cap, 16 workers):**
  All **`4 / 4`** remaining cases proved **`INFEASIBLE`** in `14.5–16.3s` each:

| `(a, s_par)` | Stage 1 (20-comp) | Stage 2 (full 82-token) | Branches | Conflicts | Time |
|---:|---|---|---:|---:|---:|
| `(4, 0)` | `UNKNOWN` (50.69s) | **`INFEASIBLE`** | 175,247 | 4,935 | 14.54s |
| `(7, 0)` | `UNKNOWN` (50.55s) | **`INFEASIBLE`** | 181,588 | 5,612 | 14.83s |
| `(37, 0)` | `UNKNOWN` (50.94s) | **`INFEASIBLE`** | 193,051 | 8,761 | 15.70s |
| `(37, 1)` | `OPTIMAL` (34.94s) | **`INFEASIBLE`** | 187,845 | 10,016 | 16.29s |

**Final exact verdict:** **`82 / 82` canonical cases PROVED `INFEASIBLE`**
(`0 SAT`, `0 UNKNOWN`, `204.4s` total end-to-end).

## Scope limits

- Excludes **$K \le 41$** (including 26, 29, 37, and Finnish-41 alphabets) for
  every relative opposite-slot swap `swap(p + A, p + A + 41)` under every
  arbitrary deterministic trigger subset `T_sub subset H`, both pre- and
  post-rotation, under common `raw 1` reset and the 60 weak ties.
- Does **not** exclude $K \ge 42$ triggered opposite swaps (e.g., 52/58/60/68
  alphabets with arbitrary trigger subsets `T_sub subset 0..81`), non-opposite
  swaps ($D \ne 41$), input-dependent rotation strides, or state-dependent
  (non-input-determined) triggers.

## Reproduction

```text
uv run --no-project --with ortools python -B experiments/hold2_trig_all41_k41_exact.py
```

Input, script, and planted-key hashes are recorded in `experiments/hold2_trig_all41_k41_exact.json`.
