# N2302: Model-Free Corpus Forensics & Exact Obstruction Theorems from Post-Divergence Literal Re-Synchronizations, Non-Commuting Isomorph Windows, and Lag-4 Multiplicity Decomposition

## 1. Objective & Scope

Purely model-free structural forensics on `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`, zero-based, header-inclusive intervals `[start:end)`), with zero heuristic search, zero alphabet cap, and zero language/layout assumptions. Observations, alignment hypotheses, and model-conditional deductions are strictly separated.

## 2. Four Verified Structural Theorems

### Theorem 1 — Exact Obstruction to Pure Two-Layer `82+1` Hidden-Card Layer 2 (`swap(outer[y], outer[82])`) at `E4[35:41]` vs `E5[35:41]`

- **Ciphertext observation:**
  - `E4[35:41] = [54, 79, 75, 48, 54, 55]` (peeled `82+1` tokens: `[2, 79, 54, 48, 79, 9]`)
  - `E5[35:41] = [54,  5, 49, 48, 54, 55]` (peeled `82+1` tokens: `[2, 47, 75, 48, 47, 9]`)
  - Both panels agree literally across `E4[38:41] == E5[38:41] == [48, 54, 55]` (3-symbol random match probability $1/83^3 = 1.75 \times 10^{-6}$), sitting inside the interleaved `E4/E5` literal-sync region (`[1:21], [25:28], [29:32], 35, [38:41], 42`).
- **Model-conditional deduction (assuming synchronized equal Layer-1 output `y_E4(39) == y_E5(39)` across `E4[38:41] == E5[38:41]`):**
  - Under **any** pure two-layer `swap(outer[y], outer[82])` hidden-card cipher (arbitrary Layer 1, shared `outer_0`), emitting `54` at `pos 35` moves `54` into hidden slot `82`.
  - At `pos 36`, `E4[36]=79` (token `79`) and `E5[36]=5` (token `47`) move `54` into **two distinct active slots** `y_E4(36) != y_E5(36)`.
  - Neither `pos 37` nor `pos 38` touches `54`. Thus emitting `54` at `pos 39` in both panels forces `y_E4(39) = tok 79 != tok 47 = y_E5(39)` — while both neighbors `38` and `40` agree in peeled tokens (`48 == 48`, `9 == 9`). **Direct contradiction to pure two-layer `swap(outer[y], outer[82])`.**

### Theorem 2 — Exact Obstruction to 1-Step Bijective Accumulators & Order-Skipping (`c = y + (y >= prev)`) at `E4[28:32]` vs `E5[28:32]`

- **Ciphertext observation:**
  - `E4[28:32] = [ 4, 34, 60, 63]`
  - `E5[28:32] = [59, 34, 60, 63]` (1-cell difference at `pos 28`, followed immediately by 3-cell literal match `[34, 60, 63]`).
- **Model-conditional deduction (assuming synchronized equal Layer-1 output `y_E4(29) == y_E5(29)` across `E4[29:32] == E5[29:32]`):**
  - Any 1-step feedback layer $c_i = F(c_{i-1}, y_i)$ injective in $c_{i-1}$ (modular difference `(34-4)=30 != 58=(34-59) mod 83`, multiplicative accumulator, CBC/CFB) forces `y_E4(29) != y_E5(29)`.
  - Programmer's order-skipping `c_i = y_i + (y_i >= c_{i-1})` satisfies `4 < 34 < 59`, forcing `y_E4(29) = 33 != 34 = y_E5(29)`. **Direct contradiction.**

### Theorem 3 — Exact 3-Line Exclusion of *ALL* Plaintext-Independent Polyalphabetic Ciphers $c_t = E_t(p_t)$ & Direct Non-Commutativity Proof

- **Ciphertext observation:** Inside the clean 30-cell 3-panel alignment `E4[68:98] <-> E5[69:99]` (`f1`, `diff=+1`, 25 pairs, 5 internal repeats) and `E4[68:102] <-> W4[71:105]` (`f3`, `diff=+3`, 27 pairs, 7 internal repeats):
  - `f1^3(31) = 8` (`31 -> 33 -> 62 -> 8`, all inside `[68, 97]`) vs `f3(31) = 69` (`8 != 69`)
  - `f1^3(69) = 62` (`69 -> 31 -> 33 -> 62`, all inside `[68, 97]`) vs `f3(69) = 17` (`62 != 17`)
  - Direct composition yields **0 commuting matches and 11 non-commuting witnesses on Raw-83** (`f1 o f3 != f3 o f1` 3/3; `f3 o f9 != f9 o f3` 4/4; `f5 o f30 != f30 o f5` 2/2; `f3 o f35 != f35 o f3` 2/2) and **0 matches / 4+ diffs on Peeled-82 `[1:]`**.
- **Model-conditional deduction (assuming `E4[68:98]`, `E5[69:99]`, `W4[71:101]` encrypt the same 30-symbol plaintext under a common plaintext-independent sequence of bijections $E_t \in S_{83}$):**
  - Constant step $E_{t+1} = f_1 \circ E_t$ on `t = 68..97` forces $E_{t+3} = f_1^3 \circ E_t$ on `t = 68..95`, forcing $f_3 = f_1^3$. Refuted directly by both `x = 31` and `x = 69`. **Zero plaintext-independent polyalphabetic ciphers (any PRNG, hash, or fixed-stepping rotor machine) can produce these alignments.**

### Theorem 4 — Literal Re-Sync Census, 47-Cell `E4/E5` Survival, Reversible Peel Spectra & Lag-4 Audit

- **Every** exact literal match of length $\ge 4$ in `data/corpus.json` `raw[1:]` (`20/20`) occurs at `diff == 0` (`E1/W1` re-syncs literally at `[29:33]` and `[37:50]` after 4-cell diffs `[25:29]` and `[33:37]`; `E4/E5` re-syncs literally at `[25:28], [29:32], 35, [38:41], 42` after 1–4-cell diffs).
- Across the 47-cell shifted alignment `E4[51:98] <-> E5[52:99]` (`diff = +1`), the pair `69 -> 31` persists across 41 steps (`i = 55` and `i = 96`), alongside `47->7` (`51, 61`), `45->34` (`52, 59, 65`), and `68->30` (`54, 62`), surviving short in-place differences at `i = 56, 58, 66..67`.
- **Reversible no-double peel lag spectra (`d = 1..12`):**
  - `raw[1:]`: `[0, 5, 9, 26, 11, 12, 12, 11, 18, 11, 10, 7]`
  - `peeled 82+1`: `[5, 9, 26, 11, 17, 12, 10, 17, 9, 10, 8, 19]` (exact `-1` shift identity for lags 2..5!)
  - `order-skip`: `[12, 12, 13, 23, 15, 12, 9, 9, 11, 9, 11, 10]`
  - `mod-83 diff`: `[15, 19, 14, 12, 11, 17, 4, 12, 15, 8, 14, 4]`
  - `MTF index`: `[8, 10, 12, 6, 10, 12, 11, 9, 13, 5, 11, 9]`
- **Lag-4 multiplicity decomposition:** `16` of the `26` raw lag-4 repeats belong to just `5` repeated-passage templates (`T1`: 5x in `E1/W1/E2`; `T2`: 3x opening `E4/W4/E5[6..10]`; `T3`: 3x `E4/W4/E5[73..77]`; `T4`: 3x `E4/W4/E5[90..94]`; `T5`: 2x `E4/E5[35..39]`), accounting for `11` redundant copies and leaving **`15` independent lag-4 repeats** (vs `~12.2` uniform random expectation).

## 3. Positive Control: What Architecture Satisfies All Four Fingerprints?

A minimal constructed **2-class non-abelian right-action GAK (no hidden card)** (`deck_{t+1} = deck_t o A` on non-spaces, `deck_t o B` on spaces, where `A` = shift `+41 mod 83` and `B` = non-affine non-commuting derangement in $S_{83}$ mapping `0..40 -> 41..82`, `K = 35`) was verified to simultaneously satisfy **all four** corpus fingerprints: zero doubles, exact literal re-sync after 1-cell and 2-cell in-place diffs (including the `E4[35:41]`-style lag-4 repeat across a 2-cell diff), exact bijective isomorphs after 1-cell and 3-cell insertions, `f1^3 != f3` (`12` diffs), and `f1 o f3 != f3 o f1` (`13` diffs).

## 4. Boundaries & Scope

- Theorems 1–3 are **conditional on the stated alignment hypotheses** (`E4[38:41]==E5[38:41]` synchronized for Thm 1; `E4[29:32]==E5[29:32]` synchronized for Thm 2; `E4[68:98] == E5[69:99] == W4[71:101]` synchronized for Thm 3). They do not rule out an unstructured/coupled 83-card deck where `54` is moved by inner-deck updates, nor a non-common-reset cipher where panels diverge independently.
- The positive 2-class GAK control proves compatibility of the general sparse-class non-abelian right-action structure only; it does not establish any cipher mechanism, key, or plaintext.

## 5. Reproducibility

- Script: `experiments/corpus_resync_nonabelian_forensics.py` (`SHA-256: ccd43b671bfd3c97fac272ef12ded02ab9b12b6dbf4ba9bcceee8be7a9fb093b`)
- Output JSON: `experiments/corpus_resync_nonabelian_forensics.json`
- Corpus: `data/corpus.json` (`SHA-256: 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`)
- Command: `uv run --offline --no-project --with numpy==2.4.3 python -B experiments/corpus_resync_nonabelian_forensics.py`
