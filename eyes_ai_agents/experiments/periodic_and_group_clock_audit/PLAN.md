# N772 Plan: Arbitrary-Period Substitution (d=1..137) and Arbitrary-Set Permutation Clock Audit

## Context and Motivation
`N770` and `N771` established that:
1. `E1/W1` and `E4/E5` exhibit post-divergence literal re-syncs (`26` cells across `5` runs, `0/32` controls) and flat sliding `34`-cell IC (`0.011658`), ruling out static/rare-epoch 37-char LRU homophony (`G1`, `G2`).
2. `H3` (`E4[68:102)~W4[71:105)`, offset `+3`, `R=7`) and `H5` (`W1[29:57)~E2[34:62)`, offset `+5`, `R=7`) together exclude `Z/83Z` abelian shift conjugation (`q(y) - q(x) = D_w mod 83`).

This experiment resolves the two natural non-`Z/83Z` position-keyed families that explain literal re-syncs and flat `IC_34` without requiring `Z/83Z` single-cycle structure or `H2 (E4/E5)`:
1. **General Periodic Substitution `c_t = S_{t mod d}(p_t)` for ALL `d = 1..137`:**
   `N263` previously tested only `d = 1..16` under `{H1, H2, H3}` (before `H5` was identified in `N759`). Here we test every `d in 1..137` with arbitrary injective phase tables `S_0, ..., S_{d-1}` (no `<=37` cap, no `83` carrier limit) across `{H3}`, `{H5}`, `{H1}`, `{H3, H5}`, `{H1, H3, H5}`, and `{H1, H2, H3, H5}`.
   For any surviving `d` under `{H3, H5}` or `{H1, H3, H5}`, we also report whether adding the **literal prefix/re-sync consistency** or **observed symbol count** constrains `S_r`.
2. **Arbitrary-Permutation Clock `c_t = g^t(S_0(p_t))` (for ANY bijection `g` on ANY set `X`, multi-cycle or infinite allowed):**
   Under `c_t = g^t(S_0(p_t))`, any shared-input window with offset `delta` realizes `g^delta`, regardless of `g`'s cycle decomposition or `S_0`. We run exact partial-bijection composition closure on `{H3, H5}` (`E[3]=phi_3, E[5]=phi_5` and inverses) and `{H1, H3, H5}` (`E[35]=phi_1`), without assuming `H2` or `H1` for `{H3, H5}`.

## Calibration (Synthetic Controls)
Before target evaluation:
1. **Periodic oracle:** Generate synthetic 9-panel corpora under periodic `S_{t mod d}` (`d = 7, 17, 29, 43`) with planted repeated passages at offsets `+3` and `+5`; verify the detector retains the true period `d` (0 false exclusions) and rejects deliberately non-periodic conflicting windows.
2. **Group-clock oracle:** Generate synthetic multi-cycle `g in S_83` (e.g., cycles of lengths `8 + 11 + 17 + 47`) with planted passages at offsets `+3` and `+5`; verify partial-bijection composition closure accepts all valid witnesses and rejects an explicit 4-edge contradiction.

## Falsifier / Stop Rules
- All `data/corpus.json` positions are zero-based, header-inclusive, half-open intervals; all data previously exposed (retrospective).
- A period `d` is excluded for a window subset if and only if Union-Find merges `(r, a)` and `(r, b)` (`a != b`) at the same residue `r mod d` (violating injectivity of `S_r`).
- An arbitrary-permutation clock `g` is excluded for `{H3, H5}` if and only if exact composition/inversion closure of `E[3]`, `E[5]`, `E[-3]`, `E[-5]` derives an explicit conflict `E[m](x) = y1 != y2` (or `E[m](x1) = E[m](x2)` for `x1 != x2`).
- Total budget: `< 60` seconds. No window or period retuning after evaluation.
