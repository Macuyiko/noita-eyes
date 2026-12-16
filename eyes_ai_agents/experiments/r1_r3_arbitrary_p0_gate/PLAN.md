# N1060 Plan: Arbitrary-P0 (S_83) Local-Basin & Blind R2_uniq Recovery Capability Gate for R1 and Cap-Free R3

## Context and Motivation
`N1059` validated `R2_uniq` (repeated directed bigrams on the 917 unique prefix-tree transitions) as a fast, zero-language, zero-alphabet-cap detector that recovers flat-IC 83-homophone outer keys at unique rank #1 (`9/9`). Meanwhile `N1048`, `N1050`, and `N1053` closed structured (`affine` and `16-bit Park-Miller`) initial decks `P_0` for `R3`, leaving **arbitrary `P_0 in S_83`** open for both homophonic `R1` (`N1047`) and cap-free `R3`.

Before touching `data/corpus.json` with any heuristic `83!` optimizer, this experiment runs a strict **synthetic capability & landscape gate** on **4 fresh planted unknown-`P_0` corpora** (`2` `R1_WLEN_HOMO83` + `2` cap-free `R3_REV_TAIL`, `seeds 106000..106003`, matching exact panel lengths and shared opening prefix tree; **ZERO actual-corpus fitting**):

## Models Tested (Known Compact Trigger `G`, Unknown Arbitrary `P_0 in S_83`)
1. **`R1_HOMO83` (`2` fresh plants: `106000`, `106001`):**
   - `c_t = P_t[u_t]`, `u_t in 0..82` (`H_WPOS_37` 83-homophone encoding of 37-char English prose with space pool `{0, 1, 2, 3}`), `P_{t+1} = P_t o G_{wlen % 2}` when `u_t in {0, 1, 2, 3}` (fixed known non-commuting `G_0, G_1`), else `P_{t+1} = P_t`.
   - Objective: `R2_uniq` on the `713` unique training transitions (`E1..E4`, holding out `W4, E5` = `204` unique transitions for blind evaluation!).
2. **`R3_CAPFREE` (`2` fresh plants: `106002`, `106003`):**
   - `c_t = P_t[p_t]`, `p_t in 0..82` (mixed-case + digits + punctuation English prose, `K <= 83`, ZERO alphabet cap, space = `0`), `P_{t+1} = P_t o (G_REV_TAIL if p_t == 0 else R_37)`.
   - Objective: `R2_uniq` on training panels `E1..E4` (`713` unique transitions), evaluating held-out `W4, E5` (`204` unique transitions) after freezing the selected key.

## Part A: Exact Landscape & Local-Basin Profile (`d = 0, 1, 2, 4, 8, 16, 32, random`)
For each of the 4 plants, evaluate training `R2_uniq` at:
- Exact true `P_0` (`d = 0`),
- `200` random 1-swap neighbors (`d = 1`),
- `32` random Cayley-distance perturbations at each of `d = 2, 4, 8, 16, 32` swaps,
- `64` uniform random `P_0 in S_83`.
This directly measures whether `R2_uniq(P_0)` forms a **smooth recoverable funnel** or a **flat golf-course avalanche plateau**.

## Part B: Blind Multi-Restart Simulated Annealing Recovery Gate (`ZERO` Actual Fits)
- From uniform random starting `P_0 in S_83` (`4` restarts × `5,000` single-swap proposals = `20,000` evaluations per plant, geometric cooling `T: 8.0 -> 0.25`), maximize training `R2_uniq` (`E1..E4`).
- Freeze the best training key and evaluate held-out `W4, E5` exact decoded-symbol match rate (`%` exact matches to true `u_t`/`p_t` on `W4, E5`, AND held-out `R2_uniq`).
- **Frozen capability gate:** A family passes ONLY IF **both `2/2` plants** achieve `>= 80%` held-out `W4, E5` exact symbol recovery (or `>= 90%` held-out `R2_uniq` of true key). If the gate fails, **ZERO actual-corpus fitting** is authorized; report the landscape diagnosis candidly.

## Independent Verification & Stop Rules
- Independent auditor `check.py` (no imports from `run.py`) re-implements both `R1` and `R3` decryptors from scratch, verifies 100% roundtrip decryption of all 4 planted corpora, verifies true vs. selected training/held-out `R2_uniq` and held-out symbol accuracies, and verifies hashes.
- Runtime budget: `< 60` seconds. No retries, extra restarts, or target fitting if calibration fails.
