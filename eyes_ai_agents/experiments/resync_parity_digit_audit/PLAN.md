# N1045 Plan: Re-Sync Breakage, Four-Way Overlap, Shift-Parity Scan, and Base-5 Digit Divergence Audit

## Context and Motivation
Following `docs/WORKING_DIRECTION.md` and `docs/PREMISE_EVIDENCE_MAP.md`, this short, solver-free structural diagnostic tests four targeted, economical questions on the sole canonical 1,036-symbol corpus (`data/corpus.json`, zero-based, header-inclusive, half-open intervals; retrospective analysis of already-exposed data, no plaintext or key claims):

1. **Part A — Re-Sync & Isomorph Boundary-Breakage Anatomy:**
   - Inspect exact left/right flanks of `H3` (`E4[68:102)~W4[71:105)`), `H5` (`W1[29:57)~E2[34:62)`), `H1` (`E2[39:71)~E2[74:106)`), `H2` (`E4[57:90)~E5[58:91)`), and the five post-divergence literal re-sync runs (`E1/W1[29:33)`, `E1/W1[37:50)`, `E4/E5[25:28)`, `E4/E5[29:32)`, `E4/E5[38:41)`).
   - **Single-cell glitch vs. full desync check:** Skipping exactly one breaking flank cell (`start - 1` or `end`), measure how many consecutive cells immediately beyond the break remain compatible with the frozen partial bijection and how many extra repeat checks (`delta_R`) they add.
   - **Block-boundary alignment check (`m in {2, 3, 4, 5}`):** Check residues `pos mod m` and `(pos - 1) mod m` across all literal prefix break points (`3, 6, 10, 21, 25`) and all `E1/W1` and `E4/E5` burst endpoints (`21, 25, 28, 29, 32, 33, 37, 38, 41, 50`).

2. **Part B — Four-Way `E1 / W1 / E2(early) / E2(late)` Overlap Chain:**
   - Examine the 23-cell core where `H5` (`W1[29:57)~E2[34:62)`) and `H1` (`E2[39:71)~E2[74:106)`) overlap (`W1[34:57) -> E2[39:62) -> E2[74:97)`), alongside `E1[34:50)`.
   - Compute the exact induced map `H1 o H5`, its repeat count `R`, cycle/fixed-point structure, exact leftward/rightward extension bounds beyond `[34:57)`, and exact cell-level breakage causes.

3. **Part C — Even-Shift vs. Odd-Shift Isomorph Parity & Orientation Histogram Audit:**
   - All four registered non-literal isomorphs have **odd** index shifts (`H2: +1`, `H3: +3`, `H5: +5`, `H1: +35`, mapping upright <-> inverted triangles), whereas the literal re-syncs have **even** shift (`0`).
   - Run an exact corpus-wide forward non-literal, non-overlapping isomorph scan (`start >= 1` body-only primary, and `start >= 0` full secondary) computing maximum `R = L - D` and counts of maximal windows with `R >= 5` and `R >= 6`, split strictly by `(start_b - start_a) % 2` (`even` vs. `odd`), both **all-pairs** and **excluding the pinned `E4/W4` offset-3 diagonal** (matched against the 32 hash-pinned `N770` anchor-preserving Euler controls in `experiments/short_lag_resync_audit/controls.json`).
   - Also compute the total variation distance (TVD) and L1 difference between **even-index (upright)** and **odd-index (inverted)** symbol histograms on `data/corpus.json` vs. the 32 `N770` controls.

4. **Part D — Base-5 Quinary Digit-Level (`0..4`) Divergence Anatomy:**
   - Decompose every symbol `v in 0..82` into canonical base-5 digits `(d0, d1, d2)` (`v = 25*d0 + 5*d1 + d2`).
   - Evaluate mean base-5 Hamming distance, per-digit match rates (`d0, d1, d2`), max single-digit-shift concentration (`(d_k' - d_k) mod 5`), and opposite-eye-direction flip rate (`1<->3` or `2<->4`) across:
     1. The 18 differing burst pairs (`8` from `E1/W1[25:29), [33:37)` and `10` from `E4/E5[21:25), [28:29), [32:35), [36:38)`, matching N775's exact re-sync-bounded bursts; `E4/E5[41]` is noted separately in Part A), and
     2. The observed partial-bijection edge sets of `H3`, `H5`, and `H1` individually and pooled (deduplicated directed pairs).
   - Compare against **1,000 fixed-seed (`seed = 104500`) global label-relabeling controls** (uniform random bijections on `0..82`, preserving every trigram-level repeat, isomorph, burst, and histogram while destroying base-5 digit structure).

## Calibration (Synthetic Controls)
Before interpreting actual corpus metrics:
1. **Flank-skip calibration:** Synthetic 1-cell glitch flank (`delta_R = 3`, 6 cells) vs. true desync flank (`delta_R = 0`, 0 cells).
2. **Overlap-chain calibration:** Synthetic 3-panel chain verifying exact `H1 o H5` composition and exact extension break detection.
3. **Shift-parity calibration:** Synthetic alternating even/odd-alphabet corpus vs. single-alphabet corpus verifying separation in even-vs-odd max `R` and upright/inverted TVD.
4. **Base-5 digit calibration:** Synthetic single-digit-edit burst pairs (mean Hamming distance `1.0`) vs. 1,000 random `0..82` relabelings, verifying extreme low-rank detection (`0/1000 <= actual`).

## Falsifiers and Stop Rules
- All measurements are retrospective descriptive/structural diagnostics; no key, plaintext, language, or formal p-value is claimed.
- **Part A falsifier:** If skipping one breaking cell on `H3/H5/H1/H2` adds `delta_R <= 1` and fails again within `<= 3` cells, those breaks are not isolated 1-cell glitches.
- **Part C falsifier:** If `even` and `odd` max `R` (excluding the anchored `E4/W4` diagonal) and even/odd histogram TVD fall within the bulk of the 32 `N770` controls, triangle-orientation parity is not an independent signal.
- **Part D falsifier:** If base-5 Hamming distance, per-digit match rates, and shift concentration fall inside the bulk (middle 95%, ranks 25..975 of 1,000) of global `0..82` relabelings, no direct base-5 digit-level mechanism is supported by these pairs.
- Runtime budget: `< 60` seconds total. No retries or threshold retuning after viewing results.
