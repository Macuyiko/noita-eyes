# N2270. Exact algebraic weak-policy exclusions (at any $K \le 82$, zero solver search): all 551,368 linear dihedral reflections, rotate-read-to-top `rot(p + S)`, and reset-free MTF/MTB

All nine exposed panels in `data/corpus.json`, raw zero-based header-inclusive
`[1, end)` (1,027 body cells), **60 repeat-supported weak ties only**
(`hold2_offset.ties`). No alphabet-size cap (holds for every $K \le 82$), no
language, head-layout, or extra alignment assumptions. Common `raw 1` reset is
used for Theorems 1 and 2; **no common reset is required** for Theorem 3.

## Theorem 1 — All $82^3 = 551,368$ linear dihedral reflections excluded at any $K \le 82$

Model:
```python
c = deck[p]
deck[p], deck[82] = deck[82], deck[p]
deck[:82] = [deck[(M * p + A - q) % 82] for q in range(82)]   # any M, A in 0..81
deck[:82] = deck[S:82] + deck[:S]                              # any S in 0..81
```
This covers fixed global `reverse(deck[:82]) -> rot(S)` (`M = 0`), `p`-centered
reflection `reflect_around(p) -> rot(S)` (`M = 2, A = 0`), midpoint reflection
(`M = 2, A = 1`), and every linear reflection in $D_{82}$.

**Exact linear recurrence:** Tracking the slot of inner token `x` (initially at
`R[x]` after `raw 1`) gives $\text{pos}_t(x) \equiv (-1)^t R[x] + \text{off}_t \pmod{82}$
with $\text{off}_0 = 0$ and $\text{off}_{t+1} \equiv (M - 1)\text{off}_t + M(-1)^t R[T_t] + C \pmod{82}$,
where $C = (A - S) \bmod 82$. Every weak tie is a linear equation in `R[0..81]`
over $\mathbb{F}_{41}$ and $\mathbb{F}_2$.

- **Closed-form 5-tie hand proof (`W1[41..47]` vs `E2[46..52]`):** Eliminating
  the prefix shift across the 5 weak ties `(41,46), (42,47), (44,49), (45,50), (47,52)`
  forces $M(R[63] - R[44]) \equiv 0 \pmod{82}$ for all $M \not\equiv 0, 1 \pmod{41}$
  (independent of `A` and `S`!).
- **Complete verified dual-certificate sweep:** Across all **`6,724 / 6,724`**
  `(M, C)` classes (= all **`551,368 / 551,368`** `(M, A, S)` triples), exact
  RREF over $\mathbb{F}_{41} \times \mathbb{F}_2$ forces either a distinct-token
  collision `R[a] == R[b] (mod 82)` (`R[56] == R[68]` for all even `M != 0`;
  `R[44] == R[63]` and `R[2] == R[5]` for all odd `M != 1, 41`; `R[0] == R[22]`
  for `M = 1`) or an oversized mod-41 residue class (size 10 > 2 slots for
  `M in {0, 41}`). Explicit dual certificates were independently verified for
  all `82 / 82` values of `M` (with `rhs_C = 0`).
- **Planted controls:** `10 / 10` planted linear dihedral keys across
  `M in {1, 2, 3, 5, 10, 20, 40, 42, 61, 81}` satisfied every linear tie equation
  bit-for-bit with `0` false collision exclusions.

## Theorem 2 — Linear rotations `rot(M * p + S)`: exact exclusion of `M in {0, 1, 41, 42}` (328 pairs) at any $K \le 82$

Model: `emit deck[p]; swap(p, 82); sh = (M * p + S) % 82; rot(deck[:82], sh)`.
The cumulative rotation obeys the exact linear recurrence
$\text{cum}_{t+1} \equiv (1 - M)\text{cum}_t + M R[T_t] + S \pmod{82}$.

For **`M = 1`** (Chaocipher-style **rotate-read-to-top** `rot(p + S)`), the
feedback telescopes completely to $p_t \equiv R[T_t] - R[T_{t-1}] - S \pmod{82}$
for all $t \ge 1$, canceling `S` from all 60 weak ties.

- **Excluded (`328 / 6,724` pairs, `82/82` strides `S` each, any `K <= 82`):**
  - **`M = 1` (`rot(p + S)`):** Explicit 5-tie mod-41 + 5-tie mod-2 dual
    certificate forces **`R[3] == R[81] (mod 82)`** (`rhs_S = 0`), plus three
    disjoint mod-41 collision triples `[5, 47, 64]`, `[6, 22, 74]`, `[21, 51, 68]`
    (3 tokens in 2 slots!).
  - **`M = 42` (`rot(42*p + S)`):** Forces the same three mod-41 triples
    `[5, 47, 64]`, `[6, 22, 74]`, `[21, 51, 68]`.
  - **`M = 41` (`rot(41*p + S)`, parity-switched half-turn rotation)** and
    **`M = 0` (`rot(S)`, reproducing `N2260`):** Force mod-41 classes of sizes
    20, 6, 9 (> 2 slots).
- **Open:** The remaining `78` slopes `M not in {0, 1, 41, 42}` (`6,396` pairs)
  produce `0` forced `R[x] == R[y]` linear collisions under the 60 weak ties
  alone and remain open.
- **Planted controls:** `6 / 6` planted keys (`M in {0, 1, 2, 41, 42, 81}`)
  passed with `0` false collisions.

## Theorem 3 — Pure Move-to-Front (`insert p -> 0`) and Move-to-Back (`insert p -> 81`) + hidden card excluded at any $K \le 82$, even *without* common reset

For `emit deck[p]; swap(p, 82); card = deck.pop(p); deck.insert(X, card)` with
`S = 0` and `X = 0` (MTF) or `X = 81` (MTB / LRU-FIFO), every repeat visit `j`
of an inner token `T[k, j]` (previously visited at `i`) has its exact input
slot `p_j` uniquely determined by the ciphertext alone, independently of `deck0`:
$p_j = |\{T[k, m] : i < m < j\}|$ for MTF, and $81 - |\{T[k, m] : i < m < j\}|$
for MTB.

- **Planted controls (independent random `deck0` per panel):** `485/485` (MTF)
  and `439/439` (MTB) repeat visits matched 100% bit-for-bit.
- **Target (`36/60` weak ties with repeat endpoints):** **5 exact recency-rank
  mismatches**, including **2 within-panel** mismatches (ruling out even
  independent per-panel keys):
  - `E2[47]` (rank 11) `!=` `E2[82]` (rank 37) *(within-panel)*
  - `W1[44]` (rank 11) `!=` `W1[74]` (rank 24) *(within-panel)*
  - `E4[73]` (rank 31) `!=` `W4[76]` (rank 23)
  - `E4[90]` (rank 19) `!=` `W4[93]` (rank 22)
  - `W1[42]` (rank 29) `!=` `E2[47]` (rank 11)

## Scope limits

- Theorems 1–3 are **formal deductive exclusions** at any $K \le 82$ under the
  60 weak ties (common `raw 1` reset for Theorems 1–2; no reset needed for
  Theorem 3).
- Does **not** exclude `rot(M*p + S)` for `M not in {0, 1, 41, 42}`,
  input-triggered dihedral reflections (`if p in T_sub: reverse; rot(S)`), or
  `insert(p -> X)` with `0 < X < 81` or nonzero `S`.

## Reproduction

```text
uv run --no-project python -B experiments/hold2_dihedral_linrot_mtf_exact.py
```

All input, script, planted-key hashes, and verified dual certificates are saved
in `experiments/hold2_dihedral_linrot_mtf_exact.json` (`46.83s` total).
