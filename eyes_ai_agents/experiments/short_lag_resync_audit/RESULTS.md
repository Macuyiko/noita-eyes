# N770: Short-Lag Suppression, Post-Divergence Re-Syncs, and Pairwise Cyclic Certificates

## Summary
Descriptive structural audit of `data/corpus.json` (sole 1,036-symbol corpus; zero-based, header-inclusive, half-open intervals; all data previously exposed) against 32 fresh `N759`-style anchor-preserving Euler controls (`seeds 770000..770031`, all 32 admitted on attempt 1, `changed = 682..736`, preserving panel histograms, directed bigrams, zero adjacent doubles, first-4/last cells, exact repeated 4-gram counts, protected copied paths >= 4, and exact `E4[68:102)`/`W4[71:105)` anchors):

1. **Short-lag counts (`lag 1..8`):**
   - Actual corpus: `lag 1 = 0`, `lag 2 = 5`, `lag 3 = 9`, `lag 4 = 26`, `lag 5 = 11`, `lag 6 = 12`, `lag 7 = 12`, `lag 8 = 11` (`lag 2 + lag 3 = 14`).
   - Controls (`32/32` admitted): `lag 2` values `3..7` (`17/32 <= 5`); `lag 3` values `9..18` (`1/32 <= 9`, only seed `770004` at `9`); `lag 2 + lag 3` values `12..23` (`1/32 <= 14`, only `770004` at `12`).
   - Conclusion: `lag 2 = 5` is already typical of bigram- and anchor-preserving Euler trails, whereas `lag 3 = 9` (and combined `lag 2 + lag 3 = 14`) sits at the bottom tail (`1/32`) of the matched control distribution.

2. **Post-divergence literal re-sync islands (runs >= 3 at identical panel indices after `first_diff >= 1`):**
   - Actual corpus: **5 runs totaling 26 cells** across the 36 panel pairs (pairs share panels and are not independent):
     - `E1` vs `W1` (`first_diff = 25`): `[29:33)` (length 4: `[81, 21, 19, 0]`) and `[37:50)` (length 13: `[14, 21, 70, 47, 44, 48, 42, 19, 48, 13, 47, 19, 49]`).
     - `E4` vs `E5` (`first_diff = 21`): `[25:28)` (length 3: `[18, 28, 76]`), `[29:32)` (length 3: `[34, 60, 63]`), and `[38:41)` (length 3: `[48, 54, 55]`).
   - Controls: **0 of 32** controls have any post-divergence re-sync run >= 3 (`0` runs, `0` cells in all 32 controls).
   - Conclusion: The `E1/W1` and `E4/E5` post-divergence index-aligned re-sync islands are not an automatic artifact of preserved repeated 4-grams or bigram constraints in Euler trails.

3. **Pairwise `N01`/`N276` cyclic-relabeling compatibility without `H2 (E4/E5)`:**
   Evaluated on `H1 = E2[39:71)~E2[74:106)` (`delta=35`), `H3 = E4[68:102)~W4[71:105)` (`delta=3`), and `H5 = W1[29:57)~E2[34:62)` (`delta=5`):
   - Singletons `H1`, `H3`, `H5` individually: all compatible (`true`) under both fixed-offset (`delta`) and free-offset (`D_w`).
   - **Every pair** `H1+H3`, `H1+H5`, `H3+H5`, and triple `H1+H3+H5`: **incompatible (`false`)** under **both** fixed-offset `q(y) - q(x) = delta (mod 83)` and free-offset `q(y) - q(x) = D_w (mod 83)`.
   - In particular, the two `R=7` windows `H3 + H5` yield a 4-term exact `GF(83)` certificate (`H3[19]`, `H3[25]`, `H5[3]`, `H5[27]`) forcing `q(0) = q(74)` even without `H2 (E4/E5)` or `H1 (E2)`.

## Scope and Limitations
- Retrospective descriptive/algebraic audit on already-exposed `data/corpus.json`; no plaintext, key, cipher mechanism, or statistical p-value is claimed.
- `H1+H3`, `H3+H5`, `H1+H5` cyclic exclusions apply strictly to `q(y) - q(x) = D_w (mod 83)` (`Z/83Z` additive/autokey conjugation when both aligned windows reflect equal step sequences); non-`Z/83Z` state actions, homophonic divergence, and single-isomorph interpretations remain open.

## Verification
- Calibration: cooldown lag-0 synthetic check, synthetic 1-cell divergence + re-sync check, valid `Z/83Z` synthetic (`delta = 3, 5`) pass, and separate fixed/free invalid certificates rejected.
- Independent checker (`check.py`, without importing `run.py`): verifies all input/helper/plan/code/control hashes, all 32 control invariants, exact lag and re-sync counts, union-find potential consistency for fixed-offset cyclic tests, direct `GF(83)` linear-combination certificates against raw source coordinates for incompatible free-offset subsets, and RREF nullspace injectivity for compatible singletons.
- Commands:
  - `uv run --no-project python -B experiments/short_lag_resync_audit/run.py`
  - `uv run --no-project python -B experiments/short_lag_resync_audit/check.py`
