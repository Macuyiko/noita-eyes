# Experiment N2304 — Exact Model-Free Corpus Structural Atlas & Universal Algebraic Obstructions

- **Script:** [corpus_structural_atlas_obstructions.py](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/corpus_structural_atlas_obstructions.py)
- **Results JSON:** [corpus_structural_atlas_obstructions.json](file:///C:/Users/Seppe/Desktop/eyes-redo/experiments/corpus_structural_atlas_obstructions.json)
- **Corpus:** [corpus.json](file:///C:/Users/Seppe/Desktop/eyes-redo/data/corpus.json) (`sha256: 7b5be43c9c92a25646f2b3a91a4dc2690432f8f824e7780f1875285a00a1510a`)
- **Coordinates:** Zero-based, header-inclusive, half-open intervals `[start:end)`.
- **Scope & Assumptions:** Purely model-free exact corpus forensics and algebraic obstructions — zero heuristic search, zero alphabet-size cap (any $K \le 83$), zero language/layout/catalog assumptions. Runtime: `4.12s`.

---

## Executive Summary

Four brand-new model-free findings directly on `data/corpus.json` (each with `0` prior hits in `ledger.csv`):

1. **Theorem 1 (Universal Abelian-State, 1-Step Plaintext-Autokey, and Block-$b \ge 2$ Obstructions):**
   - **Abelian-State Multi-Rotor / Counter Obstruction:** Any deterministic cipher $c_t = E_{s_t}(p_t)$ with state $s_t$ evolving in **any abelian group** (including arbitrary $N$-rotor Enigma machines with space/vowel/letter-count stepping, nonlinear wirings, reflectors, and plugboards) that satisfies constant-isomorph shift equivariance $E_{s + \Delta s} = f_{\Delta s} \circ E_s$ forces $f_1 \circ f_3 = f_3 \circ f_1$. Directly refuted by **`0` commuting matches and `14/14` non-commuting witnesses** across 9 isomorph pairs (`f1, f3, f9, f5, f30, f35, h1, h2`, incl. `3/3` strictly inside `E4[68:98] <-> E5[69:99] <-> W4[71:101]`). A planted 2-counter abelian control passes with `83/83` commuting matches.
   - **Bijective 1-Step Plaintext-Autokey Obstruction:** `E4[28:32] = [4, 34, 60, 63]` vs `E5[28:32] = [59, 34, 60, 63]` directly refutes any $c_t = F(p_t, p_{t-1}, t)$ injective in $p_{t-1}$ under synchronized `[29:32]`.
   - **Block-Size $b \ge 2$ Obstruction:** Shift-$+1$ single-symbol bijective isomorphs (`E4[68:98] <-> E5[69:99]`, `E5[29:66] <-> W4[30:67]`, and the isolated 1-character insertion `W4[67] = 21`) directly refute fixed block-size $b \ge 2$ ciphers (Playfair, $2 \times 2$ Hill, fixed digrams/trigrams).

2. **Theorem 2 (Isolated Single-Character Insertion `W4[67] = 21` & Pure Single-Step Transition `q1`):**
   - `E5[29:66] <-> W4[30:67]` (`h1`, `d = +1`, `L = 37`, 7 repeats, 0 conflicts outside `t = 32`) and `E5[66:99] <-> W4[68:101]` (`h2`, `d = +2`, `L = 33`, 5 repeats, 0 conflicts) meet across **one single isolated inserted character** at `W4[67] = 21`.
   - The pure single-step transition `q1 = h2 o h1^-1` has **10 observed pairs**, **`0/10` fixed points**, and an open chain of length **4** (`75 -> 17 -> 19 -> 37`), directly refuting small-support single-swap stepping (without global deck motion) at `W4[67]` and ruling out order 2 or 3 for that step.
   - `f1` has an open chain of length **5** (`69 -> 31 -> 33 -> 62 -> 8`) on `[68:98]` and length **6** (`4 -> 60 -> 25 -> 26 -> 73 -> 46`) on clean `[51:98]` (order $\ge 6$).
   - All **6 pairs** among the four `+1` isomorph maps (`f1`, `h1`, `g1`, `q1`) have **`0` overlapping agreements** (`f1 vs h1: 0/11`, `f1 vs g1: 0/7`, `f1 vs q1: 0/3`, `h1 vs g1: 0/9`, `h1 vs q1: 0/4`, `g1 vs q1: 0/3`).

3. **Theorem 3 (Post-Divergence `pos [10:35)` `d = 0` Slow-Decorrelation Signal — 50,000-Trial Exact Monte Carlo):**
   - Across all 9 maximally independent 5-panel clade combinations (`{E1,W1,E2} x W2 x E3 x W3 x {E4,W4,E5}`, zero shared literal prefix past `pos 9`):
     - `pos [10:25)`: **`RAW-83 = 4.058x`** (`7..8/150`) > `PEELED-82 = 3.504x` (`6..7/150`) >> `DIFF-83 = 0.184x` (`0..1/150`).
     - `pos [10:35)`: **`d = 0` = `3.283x` random (`z = +3.73` vs `|d| = 1..20`)**; remains **`2.245x`** even after removing both `pos 20` and `pos 24`; elevated in **`9/10` independent clade pairs**.
     - Decays cleanly to random noise by `pos 35`: `[35:65) = 0.95x`, `[65:99) = 0.79x`, `[40:99) = 0.81x`.
     - Exact 50,000-trial MC on `[E1, W2, E3, W3, W4]` (`obs = 8, 11, 11` on `[10:25), [10:35), [10:40)`): `p_circ = [0.00076, 0.00058, 0.00206]`, `p_perm = [0.00084, 0.00048, 0.00188]` (all 4 tested combinations `p < 0.005` on `[10:25)` and `[10:35)`).
   - **Quantitative 2-Class GAK Decorrelation Control:** A full random 83-card shuffle `B` on spaces yields only `[1.11x, 1.02x, 0.96x, 1.03x]` on independent post-divergence plaintexts (cannot explain the `4.06x` `[10:25)` spike without strong plaintext parallelism), whereas a common global clock `A` + partial perturbation `tau` (`k = 16..20` cards per trigger) quantitatively reproduces `[3.55x, 1.60x, 1.16x, 0.93x]`, global `q1`, and low `h1 == f1` overlap (`22.4%`).

4. **Theorem 4 (Deduplicated Lag Spectrum, 3-Way Opening `W2/W3/E3`, `E3[101:109]` 7th Copy, & Base-5 Audit):**
   - Deduplicating copied passages (`560/1,027` unique body cells) corrects raw lags `1..4 = [0, 5, 9, 26]` to **`[0, 3, 3, 10]`** (lag-1 = `0` is the strict hard wall; lag-2+3 = `6` vs `~13.0` expected is a modest deficit; lag-4 = `10` vs `6.3` is `+1.5` sigma; lags 5..25 are flat noise).
   - **7 of 9** raw lag-3 repeats are copies of **one single 8-cell template** `[X, *, Y, *, *, Y, *, X]` (`E1[40:48]`, `E1[68:76]`, `W1[40:48]`, `W1[70:78]`, `E2[45:53]`, `E2[80:88]`, and newly identified 7th copy `E3[101:109]`).
   - 3-way opening isomorph `W2[12:35] <-> W3[17:40] <-> E3[18:41]` (`L = 23`, shared repeats `[6, 19]` and `[9, 11]`) gives a 1-line refutation of `g5 = g1^5` even by `pos 12..18`: `g1(81) = 81` (`W3[29] -> E3[30]`) vs `g5(49) = 81` (`W2[24] -> W3[29]`).
   - Base-5 eye-digit lag-1 equalities match exact no-double expectation (`z = -0.68, +0.89, -1.19`).

---

## Caveats & Revisit Conditions

- Theorems 1 and 2 are conditional on synchronized equal-plaintext alignment of the named windows (`E4/E5[28:32]`, `E4[68:98] <-> E5[69:99] <-> W4[71:101]`, `E5[29:66] <-> W4[30:67]`, `E5[66:99] <-> W4[68:101]`, `W2[12:35] <-> W3[17:40] <-> E3[18:41]`).
- Theorem 3's `pos [10:35)` `d = 0` slow-decorrelation signal is a pure ciphertext observation on `data/corpus.json`; its mechanism interpretation (common clock + partial-support perturbation `tau` vs strongly parallel opening plaintexts across all 5 clades) is a model-conditional deduction, not a proof of mechanism.
- Reproduce with `uv run --offline --no-project --with numpy==2.4.3 python -B experiments/corpus_structural_atlas_obstructions.py`.
