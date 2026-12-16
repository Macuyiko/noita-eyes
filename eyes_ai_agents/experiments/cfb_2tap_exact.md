# N2300: Exact Weak-Policy & Non-Common-Reset Dual-Certified Algebraic Exclusions for CBC/CFB Periodic / Polynomial-Drift Ciphers and 2-Tap Fibonacci Accumulators over F_83 and Peeled Z_82

## 1. Objective & Scope

All four theorems operate **strictly on `data/corpus.json` `raw[1, end)`** (`1,027` body cells; `1,018` peeled `82+1` tokens `raw[2, end)`) using **strictly the 60 repeat-supported weak ties ONLY** — zero stronger alignment hypotheses, zero alphabet-size cap (any $K \le 83$ or $K \le 82$), zero language/class/layout assumptions, and zero heuristic search. Every exclusion is independently verified by multiplying explicit dual vectors directly against `M_raw` (`107,175 / 107,175` verified, **0 failures**, `27.53s`).

- **Theorem 1 (Raw-83 CBC/CFB Periodic Vigenère, with & without 9 independent per-panel IVs `off[0..8]`):**
  $$X[c_i] \equiv U \cdot X[c_{i-1}] + W[p_i] + \text{key}[i \bmod P] \; (+ \text{off}[\text{panel}]) \pmod{83}, \quad U \in \{0..82\}, \; P \in \{1..60\}.$$
- **Theorem 2 (Raw-83 CBC/CFB Polynomial Drift, with & without 9 independent per-panel IVs):**
  $$X[c_i] \equiv U \cdot X[c_{i-1}] + W[p_i] + \sum_{d=1}^{D} a_d i^d \; (+ \text{off}[\text{panel}]) \pmod{83}, \quad U \in \{0..82\}, \; D \in \{1..10\}.$$
- **Theorem 3 (Peeled `82+1` CBC/CFB Periodic Vigenère, with & without 9 independent Layer-1 per-panel IVs):**
  $$y_i \equiv U \cdot y_{i-1} + W[p_i] + \text{key}[i \bmod P] \; (+ \text{off}[\text{panel}]) \pmod{82}, \quad U \in \{0..81\}, \; P \in \{1..30\}$$
  verified via exact $\mathbb{Z}_{82} \cong \mathbb{F}_{41} \times \mathbb{F}_2$ `FIB3` and `CRT_PARITY` dual certificates.
- **Theorem 4 (Raw-83 2-Tap Ciphertext-Feedback / Fibonacci Accumulators, zero reset assumption):**
  - **4a (Pure 2-tap lags `(1, 2)`):** $X[c_i] \equiv U_1 X[c_{i-1}] + U_2 X[c_{i-2}] + W[p_i] \pmod{83}$ across all $83^2 = 6,889$ pairs.
  - **4b (2-tap + linear clock & exp-clock):** $+ S \cdot i$ (`6,889` pairs) and $a^i \cdot W[p_i]$ (`564,898` triples).
  - **4c (All 10 lag pairs $1 \le L_1 < L_2 \le 5$):** `68,890` pairs pure and `68,890` pairs with 9 independent per-panel IVs.

## 2. Mandatory Real-Encryption Planted Controls

`10 / 10` real end-to-end planted encryption controls (all obeying the 60 weak ties, across `K = 41` and `K = 58`, including 100%-excluded periods `P = 18, 26`, quartic drift `D = 4`, Peeled-82 `P = 15, 30` behind real `swap(outer[y], outer[82])`, pure Fibonacci `(1, 1)`, exponential-clock 2-tap, and lag-`(2, 4)` + IV) passed with **0 false exclusions**.

## 3. Results (`107,175 / 107,175` Dual Certificates Verified, 0 Failures)

| Theorem / Family | Scope | Tested | Excluded (Certs Verified) | Highlights |
|---|---|---:|---:|---|
| **Thm 1a**: Raw-83 CFB-Vig (`no_iv`) | `P=1..60, U=0..82` | `4,980` | **`855`** (`100%`) | **100% (`83/83 U`) excluded** at ALL 10 periods `P in {1,2,3,4,6,7,9,13,18,26}` |
| **Thm 1b**: Raw-83 CFB-Vig (`+9 IVs`) | `P=1..60, U=0..82` | `4,980` | **`850`** (`100%`) | **100% (`83/83 U`) excluded EVEN WITH 9 per-panel IVs** at ALL 10 periods `P in {1,2,3,4,6,7,9,13,18,26}` |
| **Thm 2a**: Raw-83 CFB-Poly (`no_iv`) | `D=1..10, U=0..82` | `830` | **`342`** (`100%`) | `D=1: 83/83`; `D=2,3,4: 82/83` (sole survivor `U=47`); `D=5: 8/83` |
| **Thm 2b**: Raw-83 CFB-Poly (`+9 IVs`) | `D=1..10, U=0..82` | `830` | **`331`** (`100%`) | `D=1: 82/83` (`U=0` only); `D=2,3,4: 81/83` (`U in {0,47}` only; `U=1` CBC excluded!) |
| **Thm 3a**: Peeled-82 CFB-Vig (`no_iv`) | `P=1..30, U=0..81` | `2,460` | **`903`** (`FIB3=744, CRT=159`) | `100%` at `P=1,3`; `79..81/82` at `P in {2,5,6,10,15,25,30}` |
| **Thm 3b**: Peeled-82 CFB-Vig (`+9 IVs`) | `P=1..30, U=0..81` | `2,460` | **`685`** (`FIB3=636, CRT=49`) | `79/82` excluded even with 9 Layer-1 IVs at `P in {1,2,3,5,6,10,15,30}` |
| **Thm 4a**: Raw-83 Pure 2-Tap `(1, 2)` | `U1,U2 in 0..82` | `6,889` | **`6,886`** (`99.956%`) | Only 3 survivors: `(3,64), (48,41), (50,3)` (rank 50, null dim 33) |
| **Thm 4b**: Raw-83 2-Tap + clock | `+S*i` / `a^i*W[p]` | `6,889` / `564,898` | **`963`** / **`78,989`** (`13.98%`) | Exact dual-certified exclusions across `564,898` triples |
| **Thm 4c**: Raw-83 All 10 Lag Pairs | `1<=L1<L2<=5`, pure / `+IV` | `68,890` / `68,890` | **`16,103`** (`23.37%`) / **`7,154`** (`10.38%`) | Highest non-`(1,2)`: `(2,4)` at `2,088/6,889` (`30.31%`) |

## 4. Boundaries & Remaining Open Scope

- Peeled `82+1` Theorem 3 assumes common `outer_0` Layer-2 reset while allowing independent Layer-1 per-panel IVs; Raw-83 `+IV` Theorems 1b, 2b, 4a, 4c require **no common starting state or key offset across panels**.
- Surviving parameter tuples (e.g., `P not in {1,2,3,4,6,7,9,13,18,26}` for Raw-83 CFB-Vig, `U=47` for `D=2..4` CFB-Poly, the 3 surviving pure 2-tap pairs `(3,64),(48,41),(50,3)`, and nonlinear/stateful feedback mechanisms) remain compatible with the 60 weak ties alone.

## 5. Reproducibility

- Script: `experiments/cfb_2tap_exact.py` (`SHA-256: 426c17f2597e751599ee4b21b774290b4a42d04a857a57aa8fb902a38bc814f0`)
- Output JSON: `experiments/cfb_2tap_exact.json`
- Corpus: `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`)
- Command: `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/cfb_2tap_exact.py`
