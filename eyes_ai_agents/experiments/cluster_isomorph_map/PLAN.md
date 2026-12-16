# N1055 Plan: Complete 9-Panel Isomorph Cluster, Triangle-Composition, and Indel-Timeline Map

## Context and Motivation
`N1045` uncovered `15+` deranged isomorph windows with `R >= 5` across both even and odd shifts (`0/32` matched `N770` controls have any `R >= 5` window), notably surfacing `W4[34:67) ~ E5[33:66)` (`shift -1, R=6`), `W4[68:101) ~ E5[66:99)` (`shift -2, R=5`), `W1[60:87) ~ E2[70:97)` (`shift +10, R=5`), and `W1[62:87) ~ E2[37:62)` (`shift -25, R=5`) alongside `H1`, `H3`, `H5`, and `W1+30`.

Without assuming any cipher family, alphabet cap, language, or plaintext equality, this experiment builds the **complete model-free 9-panel alignment and overlap map** on `data/corpus.json` (`1,036` full / `1,027` body cells, zero-based, header-inclusive, half-open intervals; retrospective descriptive analysis of exposed data):

## Four Frozen Analyses
1. **Part A — Complete 9×9 Panel-Pair Maximal Deranged Isomorph Matrix (`start >= 1`):**
   - Compute exact `max_R` for all `45` unordered panel pairs `(pa, pb)` (`pa <= pb`, non-overlapping when `pa == pb`), plus every distinct diagonal-maximal deranged window with `R >= 4`.
   - Partition the `45` pairs into **Cluster 1** (`{E1, W1, E2}`, 6 pairs), **Cluster 2** (`{E4, W4, E5}`, 6 pairs), **Middle** (`{W2, E3, W3}`, 6 pairs), and **Cross-Cluster** (27 pairs).
   - Compare Cluster 1, Cluster 2, Middle, and Cross-Cluster `max_R` and `R >= 5` counts against all **32 hash-pinned `N770` anchor-preserving Euler controls** (`experiments/short_lag_resync_audit/controls.json`).

2. **Part B — Cluster 2 (`E4, W4, E5`) Triangle-Composition & Indel-Timeline Audit:**
   - Audit the exact 3-way alignment `E4[68:98) <-> W4[71:101) <-> E5[69:99)` where shifts satisfy `(+3) + (-2) = +1`: check all 3 pairwise bijections, exact composition identity `(W4->E5) o (E4->W4) == (E4->E5)` on every cell, exact conflict cell at `E4[98]/W4[101]/E5[99]` (and `E4[67]/W4[70]/E5[68]`), and exact relation to `H2` (`E4[57:90)~E5[58:91)`).
   - Audit the newly surfaced **`W4[34:67) ~ E5[33:66)` (`shift -1, L=33, R=6`)** window: exact left/right flank breakage & skip-1 continuation, exact overlap with `E4/E5[38:41)` (comparing `E4` vs `W4` at `shift +1`), exact transition across `W4[67]/E5[66]` into `W4[68:101) ~ E5[66:99)` (`shift -2`, a `+1` indel in `W4` relative to `E5`!), and compatibility with `H2`.

3. **Part C — Cluster 1 (`E1, W1, E2`) Four-Copy (+ Partial 5th Copy) Alignment Block Audit:**
   - Audit the 4-copy block `{W1[34:57), W1[64:87), E2[39:62), E2[74:97)}` (23 cells each, shifts `+30, +5, +40, -25, +10, +35`), plus the partial 5th copy `E1[34:50)` (16 cells):
     - Check all `C(4, 2) = 6` pairwise deranged bijections, exact cycle/path decompositions, exact flank extensions of every pair, and exact divergence positions across all 4 copies.
   - Check whether the Cluster-1 23-cell core pattern shares any `R >= 4` match with Cluster 2 (`E4, W4, E5`) or Middle (`W2, E3, W3`).

4. **Part D — Whole-Corpus Panel Coverage Timeline (`E1..E5`):**
   - For each of the 9 panels, measure exact cell coverage by (a) shared literal openings, (b) post-divergence literal re-syncs, and (c) verified `R >= 5` deranged isomorphs, and check exact panel-end alignments (do panels end on synchronized lengths or aligned motifs?).

## Calibration & Independent Verification
- Calibrate the 9×9 pair-matrix and 3-way/4-way composition checker on a synthetic 3-copy + 1-indel fixture (verifying exact shift sum `(+3) + (-2) = +1` and exact break detection).
- Independent auditor `check.py` (no imports from `run.py`) independently verifies hashes, the full 9×9 `max_R` matrix on `data/corpus.json` and all 32 `N770` controls, every Cluster-1 and Cluster-2 pairwise bijection and exact triangle composition, and all flank skips.
- Runtime budget: `< 30` seconds. Retrospective descriptive analysis only; no plaintext equality, key, or p-value claimed.
