# N2277 — Exact Reset-Free & Weak-Policy Algebraic Exclusions for Non-Deck Ciphertext-Autokey, Two-Layer Multiplicative Accumulators, and 2-Tap / 3-Tap Conjugated LFSRs Over $\mathbb{F}_{83}$

## Scope & Method
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive raw body coordinates `raw[1, end)`.
- **Alignment policy:** Strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`; minimum raw index across all 60 ties is `30`). No stronger alignment assumptions, no language/layout/class assumptions, and **no alphabet-size cap** (holds for every $K \le 83$, or $K \le 82$ for Layer-1 mod-82 accumulators).
- **Script:** `experiments/autokey_multacc_lfsr_exact.py` (`SHA-256: f5ba2884f90d5f85d90dc7b12680cedb891a5333625eda5d1ace6fa46d905e9d`), total runtime `15.095s`.
- **Proof method:** Exact linear algebra (RREF over $\mathbb{F}_{83}$) with **100% independent dual-certificate verification**: for every single excluded parameter tuple, we construct $y \in \mathbb{F}_{83}^{60}$ and directly verify $y^T M \equiv e_u - e_v \pmod{83}$ ($u \neq v$), forcing $X[u] \equiv X[v] \pmod{83}$ and contradicting injectivity of the secret final substitution $\pi = X^{-1} \in S_{83}$.

## Planted Compatibility Controls (`18 / 18 PASS`)
All 18 planted controls (satisfying the 60 weak ties, with independent random per-panel initial states and random secret substitution $\pi \in S_{83}$) passed with **0 false exclusions**:
- **Theorem 1 (`3/3 PASS`):** Random nonlinear no-double tables $F(c_{i-1}, p_i)$ at $K \in \{41, 60, 82\}$ -> `0` conflicts.
- **Theorem 2 (`6/6 PASS`):** Multiplicative accumulators at $(A, g, S, B, K) \in \{(1,2,0,0,41), (1,2,1,0,41), (1,2,7,0,58), (1,5,41,0,82), (1,2,13,19,60), (7,2,29,0,52)\}$ with independent per-panel `c_prev` -> `0` forced collisions.
- **Theorem 3 (`6/6 PASS`):** 2-tap LFSRs at $(A, B, K) \in \{(1,1,41), (1,0,58), (0,1,60), (3,64,52), (17,53,82), (82,41,37)\}$ with independent per-panel `(x_0, x_1)` -> `0` forced collisions.
- **Theorem 4 (`3/3 PASS`):** 3-tap LFSRs at $(A, B, C, K) \in \{(1,1,1,41), (13,29,71,58), (0,0,1,82)\}$ with independent per-panel `(x_0, x_1, x_2)` -> `0` forced collisions.

## Main Results

### Theorem 1 — Universal Stationary 1-Step Ciphertext-Autokey / Markov / Quasigroup Exclusion (`100% EXCLUDED`)
- **Model:** $c_i = F(c_{i-1}, p_i)$ for **any** function $F: \{0..82\} \times H \to \{0..82\}$ (no deck, no linearity, no bijection, no no-doubles restriction, no $K$ cap, **no common reset**).
- **Proof (1 weak tie):** Weak tie #12, `('E4', 68) == ('W4', 71)`, gives `E4[67:69] = [26, 79]` versus `W4[70:72] = [26, 63]`: identical preceding ciphertext symbol `26` and weak-tied plaintext $p_{E4,68} = p_{W4,71}$, yet distinct outputs `79 != 63`.
- **Scope:** Excludes every stationary 1-step ciphertext-autokey cipher, every quasigroup / Latin-square CBC/CFB mode, and every stateless no-double encoding layered over a monoalphabetic substitution.

### Theorem 2 — Two-Layer Multiplicative Accumulators (User #16 #3) & 1st-Order Affine Family
- **Model:**
  - Layer 1: rotating alphabet $y_i = (p_i + i \cdot S) \bmod 82$ (Layer-1 counter aligned at `raw 1`).
  - Layer 2: $X[c_i] \equiv A \cdot X[c_{i-1}] + g^{y_i} \pmod{83}$ (optionally $+ B$), where $X = \pi^{-1} \in S_{83}$ is any secret final substitution, $g \in \mathbb{F}_{83}^*$ is any primitive root or nonzero base, $S \in \{0..81\}$, $K \le 82$, and initial $c_{\text{prev}}$ is **completely independent per panel**.
  - Writing $a = g^S \in \mathbb{F}_{83}^*$, each weak tie $(m_1, i_1) \sim (m_2, i_2)$ yields the exact homogeneous equation $a^{-i_1}(X[c_{m_1, i_1}] - A X[c_{m_1, i_1 - 1}]) - a^{-i_2}(X[c_{m_2, i_2}] - A X[c_{m_2, i_2 - 1}]) \equiv 0 \pmod{83}$.
- **Exact User #16 #3 ($A = 1, B = 0$):** **ALL `82 / 82` (`100.00%`)** multipliers $a = g^S \in \mathbb{F}_{83}^*$ are **EXCLUDED**, with `82 / 82` dual certificates independently verified. (The proof holds even more generally for any $X[c_i] - X[c_{i-1}] \equiv a^i f(p_i) \pmod{83}$ with arbitrary $f: H \to \mathbb{F}_{83}$.)
- **Polyalphabetic multiplicative ($A = 0, B = 0$):** **ALL `82 / 82` (`100.00%`)** multipliers $a \in \mathbb{F}_{83}^*$ are **EXCLUDED** (`82 / 82` dual certificates verified).
- **All `83 * 82 = 6,806` pairs `(A, a)`:**
  - `B = 0`: **`1,005 / 6,806` (`14.77%`) EXCLUDED** (`1,005 / 1,005` dual certificates verified); full `82/82` exclusion occurs at $A \in \{0, 1\}$.
  - Arbitrary additive offset $B \in \mathbb{F}_{83}$: **`931 / 6,806` (`13.68%`) EXCLUDED** (`931 / 931` dual certificates verified; `8 / 82` at $A = 1$).

### Theorem 3 — Exact Sharp Classification of ALL `83 * 83 = 6,889` Conjugated 2-Tap LFSR / Fibonacci Mod-83 Autokey Ciphers (Reset-Free)
- **Model:** $X[c_i] \equiv A \cdot X[c_{i-1}] + B \cdot X[c_{i-2}] + \text{shift}[p_i] \pmod{83}$ for any $\pi = X^{-1} \in S_{83}$, any `shift: H -> F_83`, any $K \le 83$, and **no common reset / no header alignment** (all 60 weak ties have $i \ge 30$).
- **Exclusions:** **`6,886 / 6,889` (`99.956%`) EXCLUDED**, with **ALL `6,886 / 6,886` dual certificates independently verified** (including all `83/83` at $B=0$, all `83/83` at $A=0$, and Fibonacci $A=B=1$).
- **Exact Sharpness (ALL `3 / 3` Survivors Verified Compatible on Weak Ties):**
  Only `(3, 64)`, `(48, 41)`, and `(50, 3)` survive; for **every single one of the 3**, we constructed and independently replay-verified an **explicit injective permutation $X \in S_{83}$** satisfying all `60 / 60` weak ties (stored in `autokey_multacc_lfsr_exact.json`):
  | `(A, B)` | RREF Rank | Active Syms | Active Free | Verified 60/60 Ties | Corpus `K` (`raw[2,end)`) | Corpus `sq` (`raw[2,end)`) |
  |---|---:|---:|---:|:---:|---:|---:|
  | `(3, 64)` | 50 | 64 | 14 | YES | `83 / 83` | `15,018` |
  | `(48, 41)` | 50 | 64 | 14 | YES | `83 / 83` | `13,682` |
  | `(50, 3)` | 50 | 64 | 14 | YES | `83 / 83` | `14,004` |
- **Null calibration:** On 5 random no-double corpora of identical lengths, `6,560..6,884 / 6,889` pairs survive (vs only `3 / 6,889` on the real corpus, driven by the tight symbol reuse in the 4-copy `W1`/`E2` weak-tie subgraph).

### Theorem 4 — Complete Audit of ALL `83^3 = 571,787` Conjugated 3-Tap LFSR Autokey Ciphers (Reset-Free)
- **Model:** $X[c_i] \equiv A \cdot X[c_{i-1}] + B \cdot X[c_{i-2}] + C \cdot X[c_{i-3}] + \text{shift}[p_i] \pmod{83}$ (reset-free, any $K \le 83$).
- **Result:** **`10,214 / 571,787` (`1.79%`) EXCLUDED**, with **ALL `10,214 / 10,214` dual certificates independently verified** (`6,886` with $C = 0$ plus `3,328` strictly 3-tap triples with $C \neq 0$).

## Limits & Open Scope
- The 3 compatible LFSR-2 witnesses at `(3, 64)`, `(48, 41)`, `(50, 3)` are exposed numerical weak-tie witnesses only (`K = 83`, uniform-noise `sq`), not plaintext claims.
- Theorem 2 assumes a fixed Layer-1 stride $S$ (aligned at `raw 1`); input-dependent Layer-1 shifts $s_{i+1} = (s_i + \text{shift}[p_i]) \bmod 82$ fall outside the single-parameter $a = g^S$ equation (though their constant-window conjugated affine action was separately excluded on the `N01/N02` windows by `N04`).
- Non-affine 2-step stationary Markov tables $c_i = F(c_{i-1}, c_{i-2}, p_i)$, the `5,801` surviving `(A, a)` pairs with $A \notin \{0, 1\}$, and `561,573` surviving 3-tap LFSR triples remain open under the 60 weak ties alone.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/autokey_multacc_lfsr_exact.py
```
Full results, hashes, and witnesses: `experiments/autokey_multacc_lfsr_exact.json`.
