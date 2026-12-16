# N2271. Exact weak-policy exclusions (any $K \le 82$): all $82! \approx 4.75 \times 10^{122}$ input-independent shuffles in $S_{82}$ and exact classification of all 268,960 affine linear-feedback ciphers in $\text{AGL}(1, 82)$

Common reset at raw 1, all nine exposed panels in `data/corpus.json`, raw
zero-based header-inclusive `[1, end)` (1,027 body cells), **60 repeat-supported
weak ties only** (`hold2_offset.ties`). No alphabet-size cap (holds for every
$K \le 82$), no language, head-layout, or extra alignment assumptions.

## Theorem 1 — All $82! \approx 4.75 \times 10^{122}$ input-independent fixed shuffles $\pi \in S_{82}$ excluded at any $K \le 82$

Model: `emit c = deck[p]; swap(p, 82); deck[:82] = [deck[pi[q]] for q in range(82)]`
for **any** fixed permutation $\pi \in S_{82}$ (covering every fixed rotation,
Faro in-shuffle / out-shuffle, global reversal, and arbitrary multi-cycle
permutation).

Under any fixed $\pi \in S_{82}$, inner token `x` occupies slot
$\pi^{-(i-2)}(R[x])$ at step `i >= 2`. Two weak ties at identical time offset
`dt = +3` give:
- `(E4, 68) == (W4, 71)`: `T[E4, 68] = 25`, `T[W4, 71] = 63` $\implies R[63] = \pi^3(R[25])$.
- `(E4, 90) == (W4, 93)`: `T[E4, 90] = 25`, `T[W4, 93] = 8` $\implies R[8] = \pi^3(R[25])$.

Hence $R[63] = R[8]$, contradicting distinctness of tokens `63 != 8` for every
$\pi \in S_{82}$ and every $K \le 82$. Two planted fixed-$S_{82}$ controls
(`FARO_OUT` and `RAND_S82`, 1,018 ties each) gave `0` conflicts.

## Theorem 2 — Complete exact classification of all $40 \times 82 \times 82 = 268,960$ affine linear-feedback ciphers in $\text{AGL}(1, 82)$

Model: `emit c = deck[p]; swap(p, 82);` then map every active slot
$x \mapsto (A \cdot x + M \cdot p + C) \bmod 82$ for any unit $A \in \mathbb{Z}_{82}^*$
(`40` odd units coprime to 82), any linear input-feedback slope $M \in \{0,\dots,81\}$,
and any shift $C \in \{0,\dots,81\}$.

Exact linear recurrence: $\text{pos}_t(x) \equiv A^t R[x] + \text{off}_t \pmod{82}$
with $\text{off}_{t+1} \equiv (A + M)\text{off}_t + M A^t R[T_t] + C \pmod{82}$.
Evaluating exact $\mathbb{F}_{41} \times \mathbb{F}_2$ RREF across all
`268,960` `(A, M, C)` triples formally excludes **`107,256 / 268,960` (`39.88%`)**
at any $K \le 82$ (`40/40` representative nonzero-`M` dual certificates
independently verified):

| Multiplicative order $\text{ord}_{41}(A)$ | Units $A \bmod 41$ (count) | Excluded `(M, C)` per unit | Notes |
|---|---|---:|---|
| Even divisor of 20: `{2, 4, 10, 20}` | `{2, 4, 5, 8, 9, 20, 21, 23, 25, 31, 32, 33, 36, 39, 40}` (`15` units) | **`6,724 / 6,724` (`100%`)** | Includes binary doubling `A = 2` and dihedral reflection `A = 40 = -1` (`N2270`). Every `(M, C)` forces a distinct-token collision! |
| `{1, 40}` special (`A%41 in {1, 17, 26}`) | `{1, 17, 26}` (`3` units) | `328 / 6,724` | Excludes `4` slopes `M` (`82/82` shifts `C` each), incl. `M = 0, 41` and telescoping `M = -A mod 41` (for `A = 1`, `M = 1, 42` = rotate-read-to-top!). |
| All other `22` units (`ord in {5, 8, 40}`) | Remaining `22` units | `246 / 6,724` | Excludes `3` slopes `M` (`82/82` shifts `C` each): `M = 0`, `M = 41`, and the telescoping slope `M = -A mod 41` (`A + M = 0 mod 41`). |

- **Planted controls:** `8 / 8` planted `AGL(1, 82)` keys spanning all order
  classes (`A%41 in {1, 2, 3, 4, 9, 17, 20, 40}`) satisfied every linear tie
  equation bit-for-bit with `0` false collisions.
- **Open:** The remaining `161,704` `(A, M, C)` triples (`60.12%`) produce `0`
  forced `R[x] == R[y]` linear collisions under the 60 weak ties alone and
  remain open.

## Reproduction

```text
uv run --no-project python -B experiments/hold2_agl82_and_fixed_s82_exact.py
```

All input, script, planted-key hashes, and per-unit verified dual certificates
are saved in `experiments/hold2_agl82_and_fixed_s82_exact.json` (`48.65s` total).
