# N2299: Exact Dual-Certified Universal Algebraic Obstructions to Conjugate-AGL(1, 83) and Conjugate-AGL(1, 82) Isomorphs (Including 100% of User #16 #3 Stateful Multiplicative Accumulators)

## 1. Objective & Scope

This experiment directly tests **Direction (2)** (the stateful multiplicative-accumulator family from User #16 #3, and more generally every cipher whose synchronized repeated plaintext passages induce conjugate-affine isomorphs over $\mathbb{F}_{83}$ or $\mathbb{Z}_{82}$) via **exact linear algebra and dual-certificate verification**, with zero heuristic search, zero alphabet-size cap (any $K \le 83$ or $K \le 82$), zero language/layout/class assumptions, and **zero common-reset assumption** on Raw-83 (every panel may start from an arbitrary independent state/IV).

### Model Classes Tested

1. **Theorem 1 — Raw-83 Conjugate-$\text{AGL}(1, 83)$ Isomorphs (Zero Common-Reset, Zero Hidden-Card, Any $K \le 83$):**
   Any cipher emitting symbols in $\{0..82\}$ for which synchronized repeated plaintext passages $(A, B)$ satisfy
   $$\pi^{-1}(C'_i) \equiv a \cdot \pi^{-1}(C_i) + b \pmod{83} \qquad (a \in \mathbb{F}_{83}^*, \; b \in \mathbb{F}_{83})$$
   for a fixed arbitrary secret bijection $\pi \in S_{83}$ and passage-pair-specific constants $(a, b)$. This includes **100% of User #16 #3's two-layer construction**:
   - **Layer 1:** *any* additive-equivariant stream over $\mathbb{Z}_{82}$ — including stateful plaintext-driven rotation (`state = (state + shift[p]) % 82`), autokey, LFSR, multi-rotor, or arbitrary keystream where identical plaintext passages differ by a constant additive offset $k \pmod{82}$, with arbitrary independent per-panel initial states.
   - **Layer 2:** `delta = pow(g, y, 83)` for *any* primitive root $g \pmod{83}$, `z_i = (z_{i-1} + delta) % 83`, and arbitrary final secret substitution `c_i = pi[z_i]`.
2. **Theorem 2 — Peeled `82+1` Hidden-Card Conjugate-$\text{AGL}(1, 82)$ Isomorphs (Common `outer_0` Reset, Zero Layer-1 Reset, Any $K \le 82$):**
   Any cipher behind the `swap(outer[y], outer[82])` hidden-card layer whose Layer-1 intermediate passages satisfy
   $$\pi^{-1}(y'_i) \equiv a \cdot \pi^{-1}(y_i) + b \pmod{82} \qquad (a \in \mathbb{Z}_{82}^*, \; b \in \mathbb{Z}_{82})$$
   (evaluated on the `[1:]` peeled token windows where hidden-card synchronization holds, using exact $\mathbb{Z}_{82} \cong \mathbb{F}_{41} \times \mathbb{F}_2$ `FIB3` and `CRT_PARITY` dual certificates).
3. **Theorem 3 — Single-Passage Telescoping Obstruction for Uninterrupted 1-Step Accumulators:**
   For *any* 1-step accumulator $X[c_t] - X[c_{t-1}] = a \cdot (X[c'_t] - X[c'_{t-1}])$ ($a \ne 0$, arbitrary bijection $X$) synchronized from the opening cell $s_1$ of a single passage, summing over $k = 0..L-1$ telescopes directly to $X[c'_{s_2+L-1}] - X[c'_{s_2-1}] = a (X[c_{s_1+L-1}] - X[c_{s_1-1}])$.

### Alignment Scope (Explicit Separation of Observations vs Hypotheses)

- **Ciphertext observations:** All intervals are zero-based, header-inclusive half-open intervals `[start:start+L)` on `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`). Every tested window is an exact observed ciphertext bijection.
- **Model-conditional alignment hypothesis:** Unlike strictly-60-weak-tie tests (which do not assume untied interior positions match), Theorems 1–2 assume that the stated observed isomorph windows correspond to synchronized repeated plaintext passages. To test robustness against boundary inflation, we test **four distinct window combinations**, **symmetric both-end trims up to 3 cells (`trim_both=1..3`)**, and **strictly weak-tie-bounded spans** `[first_weak_tie, last_weak_tie]` containing zero cells outside the repeat-supported weak ties.

## 2. Mandatory End-to-End Planted Controls

Four full end-to-end stateful encryptions were generated matching exact corpus panel lengths with independent random per-panel initial states and planted repeated plaintext passages at the corpus window coordinates:

| Control | Mechanism | `K` | `rel.json` 3-Map Result | True Multipliers Recovered? |
|---|---|---:|---|---|
| `USER16_STATEFUL_K41` | `state += shift[p] mod 82`, `delta = 2^y mod 83`, secret `pi in S_83` | 41 | `1 / 551,368` survivor (`551,367/551,367` certs) | **YES — exact unique `(51, 47, 49)`**; WT-4map true quad COMPAT |
| `USER16_STATEFUL_K58` | Same stateful User #16 #3, independent panel IVs | 58 | `1 / 551,368` survivor (`551,367/551,367` certs) | **YES — exact unique `(27, 3, 13)`**; WT-4map true quad COMPAT |
| `P82_STATEFUL_AGL82_K41` | Semidirect `AGL(1,82)` stateful Layer-1 + `swap(outer[y], outer[82])` | 41 | `1 / 64,000` survivor (`63,999/63,999` certs) | **YES — exact unique mod-41 `(27, 36, 24)`** |
| `P82_STATEFUL_AGL82_K58` | Same stateful `AGL(1,82)` + hidden card | 58 | `1 / 64,000` survivor (`63,999/63,999` certs) | **YES — exact unique mod-41 `(4, 8, 31)`** |

All `4/4` end-to-end controls passed with **0 false exclusions** and **exact unique recovery** of the planted multiplier triple. (During development, the `K=58` control caught and prevented a fixed-point `u == v` overwrite bug in matrix assembly.)

## 3. Results

All **4,689,687 / 4,689,687** exclusions (`4,416,128` $\mathbb{F}_{83}$ dual certs + `273,559` $\mathbb{Z}_{82}$ `FIB3`/`CRT_PARITY` dual certs) were independently verified directly against `M_raw` with **0 failures** in **137.28s**.

### Theorem 1: Raw-83 Conjugate-$\text{AGL}(1, 83)$ (Zero Common-Reset, Any $K \le 83$)

| Window Set | Windows `[panel, start, panel, start, L]` | Syms | Edges | Tested Tuples | Excluded (Certs Verified) | Survivors |
|---|---|---:|---:|---:|---:|---:|
| `rel_json_full` | `E2[39:71]/E2[74:106]`, `E4[68:102]/W4[71:105]`, `E4[57:90]/E5[58:91]` | 70 | 83 | `551,368` (`82^3`) | **`551,368`** (`100%`) | **0** |
| `rel_json_trim_both_1` | Trimmed 1 cell off both ends `(30, 32, 31)` | 68 | 79 | `551,368` | **`551,368`** (`100%`) | **0** |
| `rel_json_trim_both_2` | Trimmed 2 cells off both ends `(28, 30, 29)` | 68 | 75 | `551,368` | **`551,368`** (`100%`) | **0** |
| `rel_json_trim_both_3` | Trimmed 3 cells off both ends `(26, 28, 27)` | 67 | 71 | `551,368` | **`551,368`** (`100%`) | **0** |
| `E2_W1_E4W4_full` | `E2[39:71]/E2[74:106]`, `W1[34:66]/W1[64:96]`, `E4[68:102]/W4[71:105]` | 72 | 79 | `551,368` | **`551,368`** (`100%`) | **0** |
| `E2_W1_E4W4_trim_right_3` | Trimmed 3 cells off right `(29, 29, 31)` | 72 | 71 | `551,368` | **`551,368`** (`100%`) | **0** |
| `E2_W1_W1E2_full` | `E2[39:71]/E2[74:106]`, `W1[34:66]/W1[64:96]`, `W1[30:57]/E2[35:62]` | 63 | 72 | `551,368` | **`551,368`** (`100%`) | **0** |
| **`WT_bounded_4map`** | Strictly `[first_tie, last_tie]`: `E2[39:63]`, `W1[34:60]`, `E4/W4[68:101]`, `W1/E2[30:52]` | 69 | 79 | **`45,212,176`** (`82^4`) | Stage 1: `551,304/551,368` (64 surv); Stage 2: **`5,248/5,248`** (`100%`) | **0** |

### Theorem 2: Peeled `82+1` Conjugate-$\text{AGL}(1, 82)$ (`[1:]` Windows, Common `outer_0`, Any $K \le 82$)

| Window Set (`[1:]`) | Syms | Edges | Tested Triples | Excluded (`FIB3` / `CRT`) | Survivors |
|---|---:|---:|---:|---:|---:|
| `p82_rel_json_full` | 70 | 80 | `64,000` (`40^3`) | **`64,000`** (`64,000` / `0`) | **0** |
| `p82_rel_json_trim_both_2` | 66 | 72 | `64,000` | **`64,000`** (`64,000` / `0`) | **0** |
| `p82_E2_W1_E4W4_full` | 70 | 76 | `64,000` | **`64,000`** (`64,000` / `0`) | **0** |
| `p82_E2_W1_W1E2_full` | 62 | 69 | `64,000` | **`64,000`** (`64,000` / `0`) | **0** |
| `p82_WT_bounded_stage1_3map` | 67 | 61 | `64,000` | `17,559` (`2,729` / `14,830`) | `46,441` |

### Theorem 3: Single-Passage Telescoping Obstruction (Uninterrupted 1-Step Accumulators)

Assuming synchronization holds from the opening cell $s_1$ of a single window (with no assumption on plaintext equality at $s_1 - 1$):

- **`E4/W4`** (`E4[67]=26, W4[70]=26`): at `E4[90]=26, W4[93]=21` (span 23), `E4[94]=26, W4[97]=21` (span 27), and `E4[100]=26, W4[103]=21` (span 33), telescoping forces $X[21] - X[26] = a(X[26] - X[26]) = 0 \implies X[21] = X[26]$.
- **`E2/E2` (within-panel)** (`E2[38]=3, E2[73]=77`): at `E2[65]=61, E2[100]=77` (span 27), telescoping forces $0 = X[77] - X[77] = a(X[61] - X[3]) \implies X[61] = X[3]$.
- **`E4/E5`** (`E4[56]=79, E5[57]=19`): at `E4[68]=79, E5[69]=9` (span 12) and `E4[86]=79, E5[87]=9` (span 30), telescoping forces $X[9] - X[19] = a(X[79] - X[79]) = 0 \implies X[9] = X[19]$.

*(Boundary note: shifting the synchronized start to `s1 + 1` avoids Theorem 3, whereas Theorem 1 survives trimming 1–3 cells off both ends and holds strictly inside the four weak-tie-bounded spans.)*

## 4. Boundaries & Remaining Open Scope

- **Excludes (conditionally on the synchronized-passage alignment of any tested window set):** ALL conjugate-$\text{AGL}(1, 83)$ isomorph ciphers (including 100% of User #16 #3 stateful/autokey/LFSR/multi-rotor multiplicative accumulators over $\mathbb{F}_{83}$, with any primitive root, any $K \le 83$, any secret $\pi \in S_{83}$, and independent per-panel states/IVs), plus all Peeled `82+1` conjugate-$\text{AGL}(1, 82)$ ciphers on `[1:]` windows (extending `N2253` to independent `data/relations.json` windows with explicit dual certificates).
- **Remains open:** Strictly-60-weak-tie-only models where untied interior positions within the observed isomorph windows contain plaintext differences that desynchronize `state` mid-window (causing `a` to change mid-window); non-affine output groups (e.g. non-abelian/nonlinear rotor compositions, higher-degree or general $S_{83}$ isomorphs); and non-isomorphic or stateful-shuffle mechanisms whose passage maps do not lie in a single conjugate of $\text{AGL}(1, 83)$ or $\text{AGL}(1, 82)$.

## 5. Reproducibility

- Script: `experiments/agl83_agl82_isomorph_exact.py` (`SHA-256: 9983b4c3fd0cc973f29914538808dfc69a2c0ab082dd14effc9e9e4c7d977563`)
- Output JSON: `experiments/agl83_agl82_isomorph_exact.json`
- Corpus: `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`)
- Relations: `data/relations.json` (`SHA-256: 909219b9a5f17edf28a90893c2661e98bb680c43492b3b4dccebf5e33a86ae1f`)
- Command: `uv run --offline --no-project --with numpy==2.4.3 --with numba==0.68.1 python -B experiments/agl83_agl82_isomorph_exact.py`
