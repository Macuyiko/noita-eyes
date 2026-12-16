# N2288 — Exact Weak-Policy & Layer-1-Reset-Free Algebraic Exclusions for Peeled `82+1` Hidden-Card Two-Layer Ciphers over $\mathbb{Z}_{82} \cong \mathbb{F}_{41} \times \mathbb{F}_2$

## 1. Objective & Architecture

Under the separated two-layer no-double architecture (User #16 #2/#6):
- **Layer 1** maps plaintext $p_{m,i}$ to an inner symbol $y_{m,i} \in \mathbb{Z}_{82}$ using an algebraic recurrence or key schedule over $\mathbb{Z}_{82}$.
- **Layer 2** maintains an 83-card hidden-card outer deck (`outer_deck[0..82]`), emitting $c_{m,i} = \text{outer\_deck}[y_{m,i}]$ and swapping $\text{outer\_deck}[y_{m,i}] \leftrightarrow \text{outer\_deck}[82]$.

Under common `raw 1` reset of Layer 2 (`outer_deck`), peeling the hidden-card swap across all nine exposed panels in [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (`raw[2, end)`, 1,018 positions) recovers the exact inner-card identity stream $T_{m,i} \in V_{82}$ ($|V_{82}| = 82$) up to a single unknown bijection $X : V_{82} \to \mathbb{Z}_{82}$ with $y_{m,i} = X[T_{m,i}]$.

Because $\mathbb{Z}_{82} \to \mathbb{Z}_{41}$ is strictly 2-to-1 and $\mathbb{Z}_{82} \cong \mathbb{F}_{41} \times \mathbb{F}_2$ by the Chinese Remainder Theorem, any valid bijection $X : V_{82} \to \mathbb{Z}_{82}$ must obey two exact algebraic obstructions:
1. **Mod-41 Pigeonhole (`FIB3`):** No three distinct tokens $u, v, w \in V_{82}$ may be forced to satisfy $X[u] \equiv X[v] \equiv X[w] \pmod{41}$.
2. **CRT Fiber-Parity (`CRT_PARITY`):** Every forced mod-41 collision $X[u] \equiv X[v] \pmod{41}$ ($u \ne v$) forces opposite parity $X[u] + X[v] \equiv 1 \pmod 2$; combining all such forced parity constraints with the raw mod-2 tie equations cannot imply $0 \equiv 1 \pmod 2$.

## 2. Scope, Controls & Dual Verification

- **Corpus & Coordinates:** Strictly `data/corpus.json` (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine panels `raw[1, end)` (1,027 body cells; 1,018 peeled tokens `raw[2, end)`), strictly the **60 repeat-supported weak ties** only.
- **No Unwarranted Assumptions:** **No alphabet cap** (valid for ANY $K \le 82$), no language, layout, or class-size assumptions, and zero heuristic search (`21.46s` total runtime; script [peeled82_z82_exact.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/peeled82_z82_exact.py), SHA-256 `f2421929f746a66869da377a5ee91a852d204f3d76d472088321bbeabdbcc7b8`).
- **Planted Compatibility Controls:** **18/18 PASS (`0` false exclusions)** across all four theorem families (`vig` $P \in \{5, 16, 30\}$, `poly` $D \in \{1, 7, 14\}$, `poly_acc` $D \in \{1, 3\}$, `mult_affine` $a \in \{1, 3, 13\}$, `1step` $A \in \{1, 19, 37\}$, `pacc` $P \in \{3, 6\}$, and `2tap` $(0,1), (5,11)$) generated through real 83-card hidden-card encryption and peeled via `hold2_offset.trace`.
- **100% Dual-Certificate Verification:** Every single one of the **2,447 exclusions** is independently checked by multiplying explicit dual vectors ($\lambda_{41} \in \mathbb{F}_{41}^m$, $\lambda_2 \in \mathbb{F}_2^m$) directly against the raw tie-equation matrix $M$.

## 3. Exact Theorems (All 2,447/2,447 Dual-Cert Verified)

| Theorem | Peeled `82+1` Layer-1 Model over $\mathbb{Z}_{82}$ (ANY $X \in S_{82}$, ANY $K \le 82$) | Tested | Excluded | Breakdown / Exact Scope |
|---|---|---:|---:|---|
| **Thm 1** | Conjugated periodic Vigenère: $X[T_i] = \text{shift}[p_i] + \text{key}[i \bmod P] \pmod{82}$ | 150 periods (`1..150`) | **23 / 150** | `FIB3=21` (`1..16, 20, 25, 30, 35, 40`) + `CRT=2` (`18, 22`). Excludes **all consecutive $P = 1..16$** plus $\{18, 20, 22, 25, 30, 35, 40\}$. |
| **Thm 2a** | Direct polynomial-drift: $X[T_i] = \text{shift}[p_i] + \sum_{d=1}^D A_d i^d \pmod{82}$ | 30 degrees (`1..30`) | **14 / 30** | **100% excluded for EVERY degree $D = 1..14$** (covering all $82^{14} = 6.23 \times 10^{26}$ schedules; exact `CRT_PARITY` proofs). Generalizes `N2260` $D_{\text{swap}}=0$ linear rotation ($D=1$). |
| **Thm 2b** | Polynomial-drift accumulator: $X[T_i] - X[T_{i-1}] = \text{shift}[p_i] + \sum_{d=1}^D A_d i^d \pmod{82}$ | 10 degrees (`1..10`) | **3 / 10** | **100% excluded for EVERY degree $D = 1..3$** (`FIB3=3`). |
| **Thm 3a** | Multiplicative scaling + constant: $X[T_i] = a^i \text{shift}[p_i] + C \pmod{82}$, $a \in \mathbb{Z}_{82}^*$ | 40 units | **40 / 40 (100%)** | `FIB3=40` across all 40 units $a \in \mathbb{Z}_{82}^*$. |
| **Thm 3b** | Multiplicative scaling + linear clock: $X[T_i] = a^i \text{shift}[p_i] + B i + C \pmod{82}$, $a \in \mathbb{Z}_{82}^*$ | 40 units | **40 / 40 (100%)** | `FIB3=39` ($a \not\equiv 1 \pmod{41}$) + `CRT=1` ($a = 1$, reducing to $D=1$ linear drift). |
| **Thm 4a** | Layer-1-reset-free 1-step autokey: $X[T_i] = A X[T_{i-1}] + \text{shift}[p_i] \pmod{82}$ | 82 values (`0..81`) | **82 / 82 (100%)** | `FIB3=82` across every $A \in \mathbb{Z}_{82}$ (no shared Layer-1 clock needed; common `outer_deck` reset only). |
| **Thm 4b** | 1-step autokey + linear clock: $X[T_i] = A X[T_{i-1}] + B i + \text{shift}[p_i] \pmod{82}$ | 82 values (`0..81`) | **79 / 82 (96.3%)** | Only $A \in \{40, 41, 81\}$ survive weak ties for arbitrary $B \in \mathbb{Z}_{82}$. |
| **Thm 4c** | Periodic-key accumulator: $X[T_i] - X[T_{i-1}] = \text{shift}[p_i] + \text{key}[i \bmod P] \pmod{82}$ | 150 periods (`1..150`) | **5 / 150** | Excluded periods: $\{1, 2, 3, 4, 6\}$. |
| **Thm 4d** | Layer-1-reset-free 2-tap LFSR: $X[T_i] = A X[T_{i-1}] + B X[T_{i-2}] + \text{shift}[p_i] \pmod{82}$ | 6,724 pairs (`Z_82^2`) | **2,161 / 6,724 (32.14%)** | `FIB3=1,736` + `CRT=425`; `4,563` pairs remain compatible with the 60 weak ties alone. |

## 4. Boundaries & What Remains Open

- **Requires Common Layer-2 (`outer_deck`) Reset:** Peeling $T_{m,i}$ across panels assumes all nine panels share the same post-`raw 1` outer deck state (Layer 1 itself is reset-free in Thms 4a and 4d). Per-panel independent outer decks are outside this theorem's scope.
- **Open Compatible Regions:** Peeled `82+1` conjugated periodic Vigenère at $P \ge 17$ outside $\{18, 20, 22, 25, 30, 35, 40\}$, direct polynomial drift of degree $D \ge 15$, accumulator polynomial drift of degree $D \ge 4$, 1-step+linear-clock at $A \in \{40, 41, 81\}$, periodic-key accumulators outside $\{1, 2, 3, 4, 6\}$, the `4,563` surviving 2-tap LFSRs, and non-linear/stateful inner decks (such as moving permutations or multi-bank rotations) remain compatible with the 60 weak ties.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 python -B experiments/peeled82_z82_exact.py`. Full hashes, control records, and sample dual certificates are saved in [peeled82_z82_exact.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/peeled82_z82_exact.json).
