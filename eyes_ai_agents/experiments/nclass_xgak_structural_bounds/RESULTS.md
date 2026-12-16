# Model-Free, Permutation-Independent Structural Bounds on `n`-Class XGAK from Corpus Literal Re-Syncs

- **Ledger ID:** `N1313`
- **Corpus:** `data/corpus.json` (`1,036` symbols, SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive, half-open intervals.
- **Script:** `analyze_nclass_xgak_resyncs.py` (exact model-free combinatorics & corpus inventory — **zero assumptions on `P_0 in S_83` and zero assumptions on `U_0, ..., U_{n-1} in S_83`**).

## Exact Corpus Literal Diff -> Immediate Re-Sync Inventory

Across the full `9`-panel corpus, exact differing intervals immediately followed by literal ciphertext re-syncs (excluding `pos 0`, where all `9` distinct headers immediately re-sync at `pos 1..2`):
- `E1 vs W1 [1:50)`: `[25:29)` (`L=4` -> `4`-char sync), `[33:37)` (`L=4` -> `13`-char sync)
- `E4 vs E5 [1:45)`: `[21:25)` (`L=4` -> `3`-char sync), `[28:29)` (`L=1` -> `3`-char sync), `[32:35)` (`L=3` -> `1`-char sync), `[36:38)` (`L=2` -> `3`-char sync), `[41:42)` (`L=1` -> `1`-char sync)
- `W4 vs E5 [1:25)`: `[21:22)` (`L=1` -> `1`-char sync)
- `E4 vs W4 [1:25)`: `[21:24)` (`L=3` -> `1`-char sync)

Taking the **`7` non-overlapping diff->re-sync blocks** in `E1/W1` + `E4/E5` (`L = 4, 4, 4, 1, 3, 2, 1`; `19` differing positions total, of which all `7` block-tail positions are mathematically guaranteed genuine plaintext differences in any right-action group cipher since $A \neq B \implies A \circ C \neq B \circ C$):

## Quantitative Survival Probabilities (English & Finnish Letter Partitions)

For non-commuting right-action `n`-Class XGAK ($P_{t+1} = P_t \circ U_{\text{class}(p_t)}$) generating $A_{83}/S_{83}$ (`N1233`), two differing length-$L$ plaintext segments re-sync iff they share the exact same class sequence at all $L$ positions (or same class counts if letter generators commute):

| Letter Partition (Excluding Space) | `q = P(same class \| p1 != p2)` | Non-Commuting (`19` pos) | Non-Commuting (`7` tails only) | Commuting Letter Gens (`7` blocks) |
|---|---:|---:|---:|---:|
| All letters 1 class (space-only / rare-punct) | 1.0000 | `1.000` | `1.000` | `1.000` |
| Rare 1-letter (`'q'` 0.1%) | 0.9979 | `0.960` | `0.985` | `0.963` |
| Rare 1-letter (`'d'` 4.3%) | 0.9129 | `0.177` | `0.529` | `0.215` |
| Single top letter (`'e'` 12.7%) | 0.7628 | `5.83e-03` | `0.150` | `1.85e-02` |
| 2 top letters (`'e','t'` 21.8%) | 0.6357 | `1.83e-04` | `4.20e-02` | `3.30e-03` |
| 2-Class `VOWELS_5` (38/62) | 0.4953 | **`1.59e-06`** | `7.31e-03` | `7.01e-04` |
| 2-Class `ETAOIN` (51/49) | 0.4652 | **`4.85e-07`** | `4.72e-03` | `5.19e-04` |
| 2-Class Halves `a..m` / `n..z` | 0.4685 | **`5.53e-07`** | `4.95e-03` | `5.36e-04` |
| 2-Class Even / Odd parity | 0.4750 | **`7.19e-07`** | `5.45e-03` | `5.72e-04` |
| Finnish 8-vowel (`VOWELS_8` vs cons.) | 0.4633 | **`4.49e-07`** | `4.58e-03` | `5.20e-04` |
| 3-Class Balanced (`33/33/33`) | 0.2948 | **`8.33e-11`** | `1.94e-04` | **`2.16e-06`** |
| 4-Class Balanced (`25/25/25/25`) | 0.2018 | **`6.21e-14`** | `1.36e-05` | **`2.22e-08`** |
| 26-Class (value-dependent / 1 per letter) | 0.0000 | **`0`** | **`0`** | **`0`** |

## Model-Free Dominant-Class Lower Bound

To achieve survival probability $\ge \alpha$ across the `19` non-commuting re-sync positions (completely independent of $P_0$ and of the permutations $U_0, \dots, U_{n-1}$):
- $\alpha = 0.05$: requires $q \ge 0.8541 \implies$ **dominant letter class weight $w_0 \ge 92.1\%$** (all minor letter classes combined $\le 7.9\%$).
- $\alpha = 0.01$: requires $q \ge 0.7848 \implies$ **dominant letter class weight $w_0 \ge 87.7\%$** (minor letter classes $\le 12.3\%$).
- $\alpha = 0.001$: requires $q \ge 0.6952 \implies$ **dominant letter class weight $w_0 \ge 81.2\%$** (minor letter classes $\le 18.8\%$).

## Conclusion & Scope

- **Deduction (conditional on right-action `n`-Class XGAK on English/Finnish prose):** Balanced non-commuting `n`-Class partitions of prose letters (`n = 2` at $p \sim 10^{-6}$, `n = 3` at $p \sim 10^{-10}$, `n = 4` at $p \sim 10^{-14}$) and value-dependent per-letter generators ($p = 0$) are overwhelmingly disfavored regardless of $P_0$ or $U_i$. Almost all prose letters ($\ge 88\text{--}100\%$) must belong to a single dominant generator class $U_0$, with distinct generators reserved for spaces, `pos 0` digits `1..9`, punctuation, or at most a sparse $\le 8\text{--}12\%$ subset of letters (unless letter generators commute, which still faces $p \sim 5\times 10^{-4}$ for 2 classes and $p \sim 2\times 10^{-6}$ for 3 classes).
- **Revisit condition:** Reopen only if differing `E1/W1` or `E4/E5` blocks are deliberately crafted to share letter-class patterns (e.g., vowel-preserving word substitutions) or if the cipher is not right-action `n`-Class XGAK.
