# N1051 Plan: Cap-Free (K Unrestricted up to 83), Language-Agnostic Entropy/IC Screen Across Four Compact Cipher Families

## Context and Motivation
`N1048` and `N1050` excluded structured `R3` keys by hard-rejecting any key with decoded symbol `p >= 37` or `p >= 27`. Similarly, many prior bounds (`N27`, `N45`–`N48`, `N62`–`N63`, `N1033`, `N1038`) relied on alphabet caps `K <= 26..41` or `K <= 69`. If the true plaintext uses a larger alphabet — such as **case-sensitive English or Finnish with digits and punctuation (`K = 63..83`)**, or an 83-symbol encoding — any `K = 27` or `K = 37` hard filter rejects the true key immediately (e.g., on an initial capital letter).

This experiment drops all alphabet-size caps (`K` unrestricted, `2..83`) and all language/slot-order assumptions, scoring every candidate key purely by **alphabet-size-agnostic, relabeling-invariant Unigram IC (`IC`), Shannon entropy (`H_1`), and Bigram Mutual Information (`MI_2`)**. Natural prose even at `K = 75..83` (mixed-case + digits + punctuation, English or Finnish) retains `IC ≈ 0.050..0.070` (`H_1 ≈ 4.3..4.7 bits`) versus uniform noise on `0..82` (`IC ≈ 0.0120`, `H_1 ≈ 6.32 bits`).

## Four Untested Cap-Free Compact Families Screened on `data/corpus.json` (`1,027` body cells, external `raw[0]`)
1. **Family 1 — Cap-Free Linear Plaintext-Autokey (`0` prior entries in `ledger.csv`; `33,948` exact keys):**
   - **1A (1st-order):** `p_t = (c_t - a * p_{t-1}) mod 83`, all `a in 1..82`, all `p_{-1} in 0..82` plus `p_{-1} = raw[0]` (`6,888` keys).
   - **1B (1st-order + progressive):** `p_t = (c_t - a * p_{t-1} - b * t) mod 83`, all `a, b in 1..82`, `p_{-1} in {0, raw[0]}` (`13,448` keys).
   - **1C (2nd-order):** `p_t = (c_t - a * p_{t-1} - b * p_{t-2}) mod 83`, all `a in 0..82, b in 1..82`, `(p_{-1}, p_{-2}) in {(0,0), (raw[0], 0)}` (`13,612` keys).
2. **Family 2 — Cap-Free 2-Element Mod-83 RC4 Stream Cipher (`rc4: 0` in `ledger.csv`; `13,778` distinct exact keys):**
   - Complete 2-element KSA `(k0, k1) in (0..82)^2` (`6,889` distinct keys, which covers all `65,536` 2-byte keys modulo 83 without duplicates) on `S = 0..82`, testing both `p_t = (c_t - k_t) mod 83` and `p_t = (k_t - c_t) mod 83` (`13,778` keys). Stage-1 screen on `E1` (`98` cells, threshold `IC(E1) >= 0.030`); all survivors scored on full `1,027` cells.
3. **Family 3 — Cap-Free Stationary-Spare + Fixed Rotation (`K = 70..82` open after `N1038`; `19,903,040` affine reserve keys via exact bijection quotient):**
   - Emit `A[p]`, swap `A[p]` with spare `H`, rotate `A` by `s in 0..81`. For any feasible initial spare `H` (`74` values not equal to `66`) and any coprime affine initial reserve ordering `(a*x + b) mod 82` (`40 * 82` maps), multiplying by `a` and shifting by `b` is a bijection on `Z_82` that preserves `IC`, `H_1`, and `MI_2` identically. Evaluating all `74 * 82 = 6,068` `(H, s')` pairs on full `1,027` body cells therefore exhausts all `19,903,040` affine reserve orders with zero alphabet cap (`K` up to `82`).
4. **Family 4 — Cap-Free Affine-`P_0` `R3` Space-Trigger (`122,508` keys, ZERO `p < K` rejection):**
   - `c = P[p]; P <- P o (G if p == 0 else R_s)` for all `6,806` affine `P_0`, `3` non-affine triggers (`G_SWAP01`, `G_REV41`, `G_INV83`), and `6` strides (`s in {1, 29, 31, 37, 41, 54}`), with **zero** out-of-alphabet rejection (`p in 0..82` all permitted!). Stage-1 screen on `E1` (`IC(E1) >= 0.030`); all survivors scored on full `1,027` cells.

## Calibration (`K = 75..83` Mixed-Case + Punctuation English & Finnish Positives)
- For EVERY family (1A, 1B, 1C, 2, 3, 4), plant fresh **mixed-case + digits + punctuation (`K = 75..83`, actual distinct chars `~55..68`)** English and Finnish corpora (`12` plants total; `K > 37` so every `K=27/37` cap filter would fail!).
- Verify the cap-free `IC` screen recovers the exact planted key (modulo proven bijection gauge for Family 3) at **rank #1** with full-corpus `IC >= 0.045` (`H_1 <= 4.9 bits`) and clear gap above the best wrong key.

## Controls & Falsifiers
- Run **4 matched global-relabeling controls** (preserving all corpus repeats, histogram, no-doubles, and isomorphs) through the identical screens and thresholds.
- **Lead threshold (frozen before viewing target):** A real key candidate must achieve full `1,027`-cell `IC >= 0.030` (and beat the maximum of all 4 matched controls) to be promoted for inspection/decoding.
- Independent auditor `check.py` (no imports from `run.py`) independently verifies hashes, planted recoveries, control maxima, and top target candidates for all 4 families.
- Runtime budget: `< 60` seconds. No threshold/family retuning after viewing results.
