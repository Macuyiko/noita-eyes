# N2273. Exact algebraic weak-policy exclusions on raw 83-card decks (NO hidden card, any $K \le 83$): all 6,889 fixed pivots, reset-free MTF/MTB, all 6,889 linear rotations, all 571,787 linear dihedral reflections, and complete $\text{AGL}(1, 83)$ classification

All nine exposed panels in `data/corpus.json`, raw zero-based header-inclusive
`[1, end)` (1,027 body cells), **60 repeat-supported weak ties only**
(`hold2_offset.ties`). **No hidden card**, **no alphabet-size cap** (holds for
every $K \le 83$), and no language, head-layout, or extra alignment
assumptions. Common `raw 1` reset is used only for `S = 0` pivot and Theorem 3;
**no common reset is required** for `S != 0` pivot or Theorem 2.

## Theorem 1 — All $83 \times 83 = 6,889$ raw-83 fixed-pivot swaps excluded at any $K \le 83$

Model: `emit c = deck[p]; swap(p, X); rot(deck, S)` for any fixed pivot
`X in 0..82` and any rotation stride `S in 0..82`.

- **`S in 1..82` (6,806 pairs, NO common reset needed):** Because 83 is prime,
  every nonzero stride has order 83. Any emitted card `c` moves to `X` and
  rotates left by `S` until its next read, pinning `p_{i+g} == (X - g*S) mod 83`
  for every repeat gap `g <= 83`. Five weak ties have unequal raw repeat gaps
  `<= 83` (including two within-panel: `W1[44]` gap 13 vs `W1[74]` gap 28;
  `E2[47]` gap 14 vs `E2[82]` gap 48), forcing `(g_u - g_v) * S == 0 (mod 83)`,
  impossible for every `S in 1..82`.
- **`S = 0` (83 pairs):** Enumerating all 83 possible initial pivot occupants
  `deck0[X]` yields **`0 / 83` survivors** on the 60 weak ties (planted `S = 0`
  control survives on all 1,027 ties; planted `S = 14` control matches `445/445`
  repeat-gap predictions bit-for-bit).

## Theorem 2 — Raw-83 pure MTF (`insert p -> 0`) and MTB/LRU-FIFO (`insert p -> 82`) excluded at any $K \le 83$, even *without* common reset

For `emit c = deck[p]; card = deck.pop(p); deck.insert(X, card)` (`X = 0` or
`X = 82`, `S = 0`), every repeat visit `j` of raw symbol `c` (previously seen
at `i`) pins `p_j = len(set(raw[k][i+1:j]))` (MTF) or `82 - len(set(...))`
(MTB) independently of `deck0`.

- **Planted controls (independent random `deck0` per panel):** `471/471` (MTF)
  and `476/476` (MTB) repeat visits matched 100% bit-for-bit.
- **Target (`36/60` weak ties with repeat endpoints):** **5 exact recency-rank
  mismatches**, including **2 within-panel** (`E2[47]` rank 12 != `E2[82]` rank
  38; `W1[44]` rank 12 != `W1[74]` rank 25; `E4[73]` 32 != `W4[76]` 24;
  `E4[90]` 20 != `W4[93]` 23; `W1[42]` 30 != `E2[47]` 12).

## Theorem 3 — Complete exact $\mathbb{F}_{83}$ classification of all $82 \times 83 \times 83 = 564,898$ raw-83 affine linear-feedback ciphers in $\text{AGL}(1, 83)$

Model: `emit c = deck[p];` then map every slot $x \mapsto (A \cdot x + M \cdot p + C) \bmod 83$
for any unit $A \in \{1,\dots,82\}$, slope $M \in \{0,\dots,82\}$, and shift
$C \in \{0,\dots,82\}$. Exact linear recurrence over the prime field $\mathbb{F}_{83}$:
$\text{pos}_t(c) \equiv A^t R[c] + \text{off}_t \pmod{83}$,
$\text{off}_{t+1} \equiv (A + M)\text{off}_t + M A^t R[c_t] + C \pmod{83}$.

- **Planted controls:** `6 / 6` planted `AGL(1, 83)` keys (`A in {1, 2, 13, 41, 42, 82}`)
  satisfied every linear tie equation bit-for-bit with `0` false collisions.
- **Exact target classification (`40,504 / 564,898 = 7.17%` formally excluded
  at any $K \le 83$; `82/82` representative dual certificates independently
  verified):**
  - **`100%` (`6,889 / 6,889` each) excluded for `4` units `A in {1, 32, 44, 82}`:**
    - **`A = 1`:** Excludes **ALL `6,889 / 6,889` raw-83 linear rotations
      `rot(M*p + S)`** (`M = 0` via 4-tie inconsistent zero row; all `M in 1..82`
      via forced `R[a] == R[b] (mod 83)` collisions!).
    - **`A = 82 = -1`:** Excludes **ALL `83^3 = 571,787` raw-83 linear dihedral
      reflections** `new[q] = old[(M*p + A_ref - q) % 83]; rot(S)` (e.g., 3-tie
      dual certificate forcing `R[3] == R[8]` at `M = 1`!).
    - **`A = 32` and `A = 44`:** Both `6,889 / 6,889` excluded (32-tie and 19-tie
      verified dual certificates at `M = 1`).
  - **All other `78` units `A`:** `166 / 6,889` `(M, C)` pairs excluded each
    (`83/83` shifts `C` at `M = 0` fixed affine shuffle and `83/83` shifts `C`
    at the telescoping slope `M = -A mod 83`).
  - **Open:** The remaining `524,394` `(A, M, C)` triples (`92.83%`) produce
    `0` forced `R[a] == R[b]` linear collisions or inconsistent zero rows under
    the 60 weak ties alone and remain open.

## Reproduction

```text
uv run --no-project python -B experiments/deck83_agl83_pivot_mtf_exact.py
```

All input, script, planted-key hashes, and all 82 verified dual certificates
are saved in `experiments/deck83_agl83_pivot_mtf_exact.json` (`113.20s` total).
