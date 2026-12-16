# N2287 — Exact Weak-Policy & Reset-Free Exclusions for Periodic Polyalphabetic, Conjugated Vigenère, Periodic-Key Accumulator, and Polynomial-Drift Ciphers Over $\mathbb{F}_{83}$ & Peeled `82+1`

## Scope & Method
- **Sole corpus:** `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`), zero-based, header-inclusive raw body `raw[1, end)` (`1,027` cells).
- **Alignment policy:** Strictly the **60 repeat-supported weak ties** (`hold2_offset.ties`). **No alphabet-size cap** (holds for every $K \le 83/82$), no language/class/layout assumptions, zero solver search.
- **Script:** `experiments/periodic_poly_drift_exact.py` (`SHA-256: 46a1b8db990c61ed104d04f6a57a3e31d005486f0e8c4f52ef0c839fb474fc62`), total runtime `1.169s`.
- **Verification:** `16 / 16` planted compatibility controls across all three theorems passed with `0` false exclusions, and **100% of all linear-algebra exclusions** (`75 / 75`) were independently verified by exact $\mathbb{F}_{83}$ dual certificates $y^T M \equiv e_u - e_v \pmod{83}$.

## Main Exact Deductive Theorems

### Theorem 1 — Arbitrary-Bijection Periodic Polyalphabetic Ciphers (`P in 1..150`, Raw-83 & Peeled `82+1`)
- **Model:** $c_{m,i} = \pi_{(i + \text{off}_m) \bmod P}(p_{m,i})$ (raw-83) or $T_{m,i} = \pi_{(i + \text{off}_m) \bmod P}(p_{m,i})$ (peeled `82+1` hidden-card stream), where $\pi_0, \dots, \pi_{P-1}$ are **completely arbitrary independent bijections** (covering Vigenère, Beaufort, Porta, Jefferson wheel, Bazeries cylinder, periodic Alberti, and non-stepping periodic 2-layer rotors at any $K \le 83/82$).
- **Reset-free (arbitrary independent panel phase offsets $\text{off}_m$, same-panel ties only):**
  - Excludes **`10` periods $P \in \{1, 2, 3, 5, 6, 7, 10, 15, 30, 35\}$** on **both** raw-83 and peeled `82+1`.
- **Common `raw 1` reset ($\text{off}_m = 0$):**
  - **Raw-83:** Excludes **`19 / 150` periods:** `1..10, 12, 13, 15, 18, 20, 25, 30, 35, 40`.
  - **Peeled `82+1`:** Excludes **`22 / 150` periods:** **all consecutive periods `P = 1..15`** plus `18, 20, 22, 25, 30, 35, 40`.

### Theorem 2 — Conjugated Periodic Vigenère & Periodic-Key Accumulator Over $\mathbb{F}_{83}$ (`P in 1..150`, ANY $\pi \in S_{83}$, ANY $K \le 83$)
- **Theorem 2a (Direct Conjugated Periodic Vigenère, common `raw 1` reset):**
  $X[c_i] \equiv \text{shift}[p_i] + \text{key}[i \bmod P] \pmod{83}$ for any secret final substitution $\pi = X^{-1} \in S_{83}$ and any `shift`, `key`.
  - **Result:** Excludes **ALL `30 / 30` consecutive periods `P = 1..30` plus `P in {35, 40}` (`32 / 150` periods; `32 / 32` dual certificates PASS)**!
- **Theorem 2b (Periodic-Key Accumulator, independent `c_prev` per panel):**
  $X[c_i] - X[c_{i-1}] \equiv \text{shift}[p_i] + \text{key}[i \bmod P] \pmod{83}$.
  - **Result:** Excludes **`11 / 150` periods: `P in {1, 2, 3, 4, 5, 6, 7, 9, 13, 18, 26}` (`11 / 11` dual certificates PASS)**!

### Theorem 3 — Polynomial-Drift Direct Polyalphabetic & Accumulator Ciphers Over $\mathbb{F}_{83}$ (ANY $\pi \in S_{83}$, ANY Coefficients $A_1, \dots, A_D \in \mathbb{F}_{83}$, ANY $K \le 83$)
- **Theorem 3a (Direct Polynomial-Drift, common `raw 1` reset):**
  $X[c_i] \equiv \text{shift}[p_i] + \sum_{d=1}^{D} A_d \, i^d \pmod{83}$.
  - **Result:** **100% EXCLUDED for EVERY degree `D = 1..28` (`28 / 28` dual certificates PASS)** — simultaneously excluding all $83^{28} \approx 5.47 \times 10^{53}$ polynomial schedules up to degree `28`!
- **Theorem 3b (Polynomial-Drift Accumulator, independent `c_prev` per panel):**
  $X[c_i] - X[c_{i-1}] \equiv \text{shift}[p_i] + \sum_{d=1}^{D} A_d \, i^d \pmod{83}$.
  - **Result:** **Sharp exact bound — 100% EXCLUDED for EVERY degree `D = 1..4` (`4 / 4` dual certificates PASS)** (all linear, quadratic, cubic, and quartic drift accumulators!), while `D >= 5` has `0` forced linear collisions on the 60 weak ties alone.

## Limits & Open Scope
- Surviving periods ($P \ge 31$ outside $\{35, 40\}$ for conjugated Vigenère; $P \ge 16$ outside $\{18, 20, 22, 25, 30, 35, 40\}$ for arbitrary-bijection peeled `82+1`), arbitrary non-periodic shared running keys / one-time pads, polynomial-drift direct schedules of degree $D \ge 29$, and polynomial-drift accumulators of degree $D \ge 5$ remain compatible with the 60 weak ties alone.

## Reproduction
```powershell
uv.exe run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/periodic_poly_drift_exact.py
```
Full results, hashes, and witnesses: `experiments/periodic_poly_drift_exact.json`.
