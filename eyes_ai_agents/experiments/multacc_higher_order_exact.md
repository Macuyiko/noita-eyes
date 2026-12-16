# N2291 — Exact Weak-Policy & Reset-Free Algebraic Exclusions for Higher-Order Two-Layer Multiplicative-Accumulator & Affine-Recurrence Ciphers over $\mathbb{F}_{83}$

## 1. Objective & Architecture

This experiment extends `N2277` Thm 2 (which excluded linear-clock multiplicative accumulators across all 82 strides) to **higher-order periodic and polynomial-clock Layer-1 schedules** combined with **general 1st-order affine-feedback accumulation over $\mathbb{F}_{83}$** (User #16 #3):
- **Layer 1** maps plaintext $p_i \mapsto y_i \in \mathbb{Z}_{82}$ via a periodic key $y_i = \text{shift}[p_i] + \text{key}[i \bmod P]$ or a polynomial clock $y_i = \text{shift}[p_i] + A i + B i^2 + C i^3 \pmod{82}$, producing a multiplicative step $g^{y_i} = M_i \cdot W[p_i] \pmod{83}$ ($M_i \in \mathbb{F}_{83}^*$).
- **Layer 2** accumulates over $\mathbb{F}_{83}$ under an arbitrary secret output bijection $X : \{0..82\} \to \mathbb{F}_{83}$:
  $$X[c_i] = U \cdot X[c_{i-1}] + M_i \cdot W[p_i] \pmod{83},$$
  with $U = 1$ for pure multiplicative accumulation (independent initial $c_{\text{prev}}$ per panel) or arbitrary $U \in \mathbb{F}_{83} = \{0..82\}$.

Every weak tie $(m_1, i_1) = (m_2, i_2)$ eliminates the unknown $W[p_i]$ identically:
$$M_{i_1}^{-1}\bigl(X[c_{m_1, i_1}] - U X[c_{m_1, i_1 - 1}]\bigr) - M_{i_2}^{-1}\bigl(X[c_{m_2, i_2}] - U X[c_{m_2, i_2 - 1}]\bigr) \equiv 0 \pmod{83}.$$

## 2. Scope, Controls & 100% Dual-Certificate Verification

- **Corpus & Coordinates:** Strictly [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (SHA-256 `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), all nine exposed panels `raw[1, end)` (`1,027` body cells), strictly the **60 repeat-supported weak ties** only, **NO alphabet cap** (valid for ANY $K \le 83$), NO language/layout/class-size assumptions.
- **Script:** [multacc_higher_order_exact.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/multacc_higher_order_exact.py) (SHA-256 `66816f365fe2a3bd52b7cc192c2bed5ab6dfbf5623c731e749fd28a0f8ffa7c8`), `23.22s` runtime.
- **Planted Compatibility Controls:** **12/12 PASS (`0` false exclusions)** across all four theorem families (`rf_p1/3/5`, `p2/3/4`, `quad`, `cubic`, `affine U=0, 17, 42`), generated through real $\mathbb{F}_{83}$ encryption with independent $c_{\text{prev}}$ per panel and arbitrary secret $X \in S_{83}$.
- **100% Dual-Certificate Verification:** Every single one of the **2,192,279 exclusions** (`0` failures) was independently verified by multiplying its explicit dual vector $\lambda \in \mathbb{F}_{83}^m$ directly against the raw tie matrix $A$ and asserting $(\lambda A) \bmod 83 = e_u - e_v$ for distinct symbols $u \ne v \in \{0..82\}$.

## 3. Exact Theorems (2,192,279 / 2,192,279 Dual-Cert Verified, 0 Failures)

| Theorem | Model over $\mathbb{F}_{83}$ (ANY $X \in S_{83}$, ANY $K \le 83$, independent $c_{\text{prev}}$ per panel) | Parameter Space Tested | Excluded | Scope / Breakdown |
|---|---|---:|---:|---|
| **Thm 1** | Reset-free same-phase periodic multiplicative accumulator ($P = 1..150$, ANY key $M[0..P-1] \in \mathbb{F}_{83}^*$, independent panel phase offsets) | 150 periods | **3 / 150** | Excludes **$P \in \{1, 3, 5\}$** completely reset-free (proves all $82^5 = 3.71 \times 10^9$ period-5 keys impossible). |
| **Thm 2** | Exhaustive periodic Layer-1 + multiplicative accumulator Layer-2 ($U = 1$, $P = 1..5$) | $1 + 82 + 6{,}724 + 551{,}368$ projective tuples (+ $P=5$) | **100.000% of ALL $P = 1..5$** | `P=1`: `1/1`; `P=2`: `82/82`; `P=3`: `6,724/6,724`; `P=4`: `551,368/551,368`; `P=5`: `100%` (reset-free via Thm 1). Covers all $3.75 \times 10^9$ periodic schedules of period $\le 5$. |
| **Thm 3** | Exhaustive cubic-clock ($\deg \le 3$) two-layer multiplicative accumulator: $X[c_i] - X[c_{i-1}] = a^i b^{i^2} c^{i^3} W[p_i] \pmod{83}$ | 551,368 triples $(a,b,c) \in (\mathbb{F}_{83}^*)^3$ | **551,368 / 551,368 (100.000%)** | Zero survivors across every linear, quadratic, and cubic clock on Layer 1. |
| **Thm 4a** | General 1st-order affine recurrence + quadratic-clock Layer 1: $X[c_i] = U X[c_{i-1}] + a^i b^{i^2} W[p_i] \pmod{83}$ | 558,092 triples $(U, a, b)$ | **524,642 / 558,092 (94.01%)** | **100% excluded** at $U = 0$ (direct quadratic-clock scaling) and $U = 1$ (pure quadratic-clock accumulator); every other $U \in \{2..82\}$ excludes `6,286..6,690 / 6,724` pairs. |
| **Thm 4b** | General 1st-order affine recurrence + period-3 multiplicative Layer 1: $X[c_i] = U X[c_{i-1}] + M[i \bmod 3] W[p_i] \pmod{83}$ | 558,092 triples $(U, r_1, r_2)$ | **558,092 / 558,092 (100.000%)** | **100% excluded for EVERY $U \in \{0..82\}$** and EVERY period-3 key (all $45.76 \times 10^6$ $(U, k_0, k_1, k_2)$ schedules). |

## 4. Boundaries & Open Scope

- Surviving families remain compatible with the 60 weak ties alone: periodic Layer-1 multiplicative accumulators at $P \ge 6$ (with arbitrary per-phase multipliers $M[0..P-1]$), polynomial-clock multiplicative accumulators of degree $D \ge 4$, the `33,450` surviving $(U \ge 2, a, b)$ triples in Thm 4a, and non-linear / stateful Layer-1 schedules (such as plaintext-driven rotating shifts or GAK permutations feeding the accumulator).
- **Reproducibility:** Run `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/multacc_higher_order_exact.py`. Full hashes, control records, and sample dual certificates in [multacc_higher_order_exact.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/multacc_higher_order_exact.json).
