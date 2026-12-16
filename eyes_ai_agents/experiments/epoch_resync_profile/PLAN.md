# N771 Plan: Epoch-Pullback, Gapped-Isomorph Scan, and Cooldown-Homophony Generative Fingerprint

## Context and Motivation
`N770` established three descriptive structural targets on `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals; all target data previously exposed):
1. `lag 3 = 9` and `lag 2 + lag 3 = 14` sit at the `1/32` lower tail of anchor-preserving Euler controls (while `lag 2 = 5` is typical at `17/32`).
2. Post-divergence index-aligned literal re-syncs total **26 cells across 5 runs** (`E1/W1[29:33)`=4, `E1/W1[37:50)`=13, `E4/E5[25:28)`=3, `E4/E5[29:32)`=3, `E4/E5[38:41)`=3), vs **0 of 32** matched Euler controls.
3. Every pair among `{H1, H3, H5}` fails `Z/83Z` cyclic relabeling `q(y) - q(x) = D_w (mod 83)`, ruling out `Z/83Z` abelian shift conjugation whenever any two of `{H1, H3, H5}` reflect shared underlying inputs.

This experiment directly tests the two surviving non-abelian cipher architectures that can simultaneously explain flat local IC (`0.0143` in `E4[68:102)`), `lag 1 = 0` + depressed `lag 3`, literal post-divergence re-syncs (`E1/W1`, `E4/E5`), and multiple `R=7` deranged isomorphs (`H3`, `H5`):
- **G2 (Rare-Trigger Epoch Permutation + 37-Symbol LRU/Cooldown Homophony):** An 83-symbol cipher permutation `S` stays frozen across stretches of text between rare triggers (per-panel or trigger-symbol), while inside an epoch each character of a 37-symbol alphabet (`a-z0-9 `) emits from a 2–3 homophone pool using deterministic least-recently-used (LRU) selection to suppress short lags.
- **G3 (Equivariant Homophonic-Choice + Shared-Update Deck / `emit-before-update`):** State `D_t` updates by `D_{t+1} = U(p_t, D_t)` (independent of which homophone was emitted), while emitting from 2–3 homophonic slots per plaintext symbol using rank-equivariant LRU selection.

## Frozen Tests and Measurements
1. **Exact Epoch-Pullback & Substitution Audit (Target Corpus Only, Deterministic):**
   - Check `E1[29:50)` vs `E2[34:55)` under `H5` (`W1[29:57)~E2[34:62)`), and pull back `E2[34:62)` via `phi_5^{-1}` and `E2[74:106)` via `phi_1^{-1}` (and `phi_5^{-1} o phi_1^{-1}` where defined) to check for hidden literal overlaps with `E1[1:50)` / `W1[1:57)` and `H1/H3/H5` consistency.
   - Scan all 36 panel pairs for **aligned-position literal mismatches bridged back to literal equality** (`run >= 3`) AND **isomorphs bridged across a 1..4 cell mismatch gap** (`total matched >= 25`, `R >= 7`), comparing actual vs `N770`'s 32 Euler controls (read-only reference).
   - Measure sliding 34-cell within-panel IC (`min, median, max`) across `data/corpus.json` vs the 32 Euler controls to test whether `data/corpus.json` shows localized low-IC or high-IC epochs.
2. **Generative Calibration & Fingerprint Comparison (No Target Key Fitting, Frozen Synthetic Texts):**
   - Using two public domain-separated 37-symbol (`a-z0-9 `) training corpora already hashed in the repo or deterministic synthetic 37-char prose (`Holmes` / `Kalevala`-style or clean synthetic Markov-3 37-char generator seeded before evaluation—specifically, a self-contained deterministic 37-symbol prose generator with shared 24-char / 20-char openings and one 34-char + one 28-char repeated passage planted into 9 panels of lengths `(99, 103, 118, 102, 137, 124, 119, 120, 114)` plus short 1-char/4-char edits matching `E4/E5` and `E1/W1` structure!).
   - Compare 16 seeds each (`771000..771015`) of:
     - **G1:** Static 83->37 LRU-cooldown homophony (baseline; no epoch shift),
     - **G2:** Rare-trigger epoch permutation + 83->37 LRU-cooldown homophony (permutation fires only at trigger threshold / rare char, staying frozen for ~30+ steps),
     - **G3:** Equivariant 83-card `emit-before-update` deck (2–3 homophone slots per 37-char symbol, MTF-by-char/fixed permutation per char, LRU slot choice).
   - Measure on every generated 9-panel corpus: `(lag 1, lag 2, lag 3, lag 4, mean_IC_34, max_deranged_R, post_diff_resync_cells)` and compare which model class reproduces ALL of `data/corpus.json`'s structural features simultaneously.

## Falsifier / Stop Rules
- All target analyses are descriptive/diagnostic; no plaintext, key, or p-value is claimed.
- If **G2** fails to preserve `E1/W1` literal re-syncs under LRU cooldown (because differing homophone histories at `[25:29)`/`[33:37)` desynchronize LRU choices at `[29:33)`/`[37:50)`!), that directly falsifies **global-LRU** homophony inside G2 and constrains homophone choice to **position-independent or short-window (`<= 3`) reset** rules.
- If **G3** fails to produce literal `[29:33)`/`[37:50)` re-syncs when `[25:29)`/`[33:37)` have distinct plaintext words, that directly falsifies G3 unless `[25:29)` and `[33:37)` are identical plaintext under distinct homophones.
- Runtime budget: `< 60` seconds. No retuning after viewing results.
