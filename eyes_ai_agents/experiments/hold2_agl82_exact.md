# N2296 — Exact Weak-Policy Classification of All 268,960 $\text{AGL}(1, 82)$ Affine / Riffle-Shuffle Hidden-Card Ciphers (`82+1` Twin of `N2273` Thm 3)

## 1. Architecture & Exact Linearization

This experiment generalizes `N2270` Thms 1–2 (which covered only $A = 1$ rotations and $A = 81 = -1$ reflections) to **all 40 multiplicative units $A \in \mathbb{Z}_{82}^*$** (including 3-way riffles $A = 3$, 5-way riffles $A = 5$, etc.):
- **Step:** Emit `c = deck[p]`; `swap(deck[p], deck[82])`; `new_deck[q] = old_deck[(A * q + M * p + C) % 82]` for $q = 0..81$.
- **Exact Recurrence on Peeled `82+1` Tokens:** Under common `raw 1` reset, tracing the hidden-card swap across `raw[2, end)` recovers the 82-token stream $T_{m,i}$ (`1,018` cells) up to a single secret post-`raw 1` slot bijection $X : V_{82} \to \mathbb{Z}_{82}$. By induction on $t = i - 2 \ge 0$, token $T$ sits at slot $x_t(T) = A^{-t} X[T] + \text{state}_t \pmod{82}$, where $\text{state}_0 = 0$ and
  $$p_t = A^{-t} X[T_t] + \text{state}_t, \qquad \text{state}_{t+1} = A^{-1}\bigl((1 - M)\,\text{state}_t - M A^{-t} X[T_t] - C\bigr) \pmod{82}.$$
  Every weak tie $p_{m_1, i_1} = p_{m_2, i_2}$ becomes an exact homogeneous linear equation over $\mathbb{Z}_{82} \cong \mathbb{F}_{41} \times \mathbb{F}_2$ in $(X[0..81], C)$ (eliminating all 82 shifts $C$ simultaneously), and is tested via the exact `FIB3` (mod-41 2-to-1 pigeonhole) and `CRT_PARITY` (forced mod-41 pairs must have opposite parity mod 2) dual-certificate obstructions from `N2288`.

## 2. Scope, Controls & 100% Dual-Certificate Verification

- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine exposed panels `raw[1, end)` (`1,027` body cells; `1,018` peeled tokens `raw[2, end)`), strictly the **60 repeat-supported weak ties** only, **NO alphabet cap** (valid for ANY $K \le 82$), NO language/layout/class-size assumptions.
- **Script:** [hold2_agl82_exact.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_agl82_exact.py) (SHA-256 `4bc80951048db2bbbe3d895b99c45af0a298d12490dfdff28d90750344b7adf7`), `29.99s` runtime.
- **Planted Controls:** **12/12 PASS** (exact algebraic roundtrip mod 82 AND `0` false exclusions, including 100%-excluded units $A \in \{5, 9, 21, 39, 77, 81\}$ and periodic riffles).
- **100% Dual-Certificate Verification:** Every single one of the **1,902 exclusions** (`0` failures) was independently verified by explicit dual vectors ($\lambda_{41} \in \mathbb{F}_{41}^{60}$, $\lambda_2 \in \mathbb{F}_2^{60}$) multiplied directly against the raw tie matrix $M_{\text{raw}}$.

## 3. Exact Theorems (1,902 / 1,902 Dual-Cert Verified, 0 Failures)

| Theorem | `82+1` Hidden-Card Model (ANY $X \in S_{82}$, ANY $K \le 82$) | Space Tested | Excluded | Exact Scope / Survivors |
|---|---|---:|---:|---|
| **Thm 1** | Complete $\text{AGL}(1, 82)$ affine/riffle shuffles: `new[q] = old[(A*q + M*p + C) % 82]` | `3,280` $(A, M)$ pairs (`268,960` $(A,M,C)$ ciphers) | **1,308 / 3,280 (39.88%)** = **107,256 / 268,960** ciphers | `FIB3 = 90`, `CRT_PARITY = 1,218`; **15 / 40 entire multiplicative riffle units** $A \in \{5, 9, 21, 23, 25, 31, 33, 39, 43, 45, 49, 61, 73, 77, 81\}$ are **100.000% excluded** across EVERY $(M, C) \in \mathbb{Z}_{82}^2$. |
| **Thm 2** | Pure multiplicative riffle + periodic shift ($M = 0$, $C_i = \text{key}[i \bmod P]$, $P = 1..15$) | `600` $(A, P)$ pairs (`40` units $\times$ `15` periods) | **594 / 600 (99.00%)** | `FIB3 = 565`, `CRT_PARITY = 29`. **100.000% (`585/585`) of ALL non-trivial riffle units $A \in \mathbb{Z}_{82}^* \setminus \{1\}$ are excluded for EVERY period $P = 1..15$!** The only `6` survivors are pure accumulated periodic rotation ($A = 1$) at $P \in \{5, 6, 10, 12, 14, 15\}$. |

## 4. Boundaries & Open Scope

- Assumes common `raw 1` reset across the nine panels. The `1,972` compatible $(A, M)$ pairs in Thm 1 (at non-excluded units $A$ with nonzero plaintext slope $M$), pure accumulated periodic rotations ($A = 1$) at $P \in \{5, 6, 10, 12, 14, 15\}$ or $P \ge 16$, and non-affine inner permutations remain compatible with the 60 weak ties alone.
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 python -B experiments/hold2_agl82_exact.py`. Full hashes, per-$A$/per-$P$ tables, and sample dual certs in [hold2_agl82_exact.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/hold2_agl82_exact.json).
