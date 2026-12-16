# Exact affine v2: partial-assignment collision pruning

This is a NEW solver experiment, not a revised result for N03. The v1 gate
failure and its original budgets remain recorded unchanged. The mathematical
model is unchanged: one common bijection q and three invertible affine maps
over F_83 on exactly E2[39:71]->E2[74:106], E4[57:90]->E5[58:91], and
E4[68:102]->W4[71:105]. These ciphertext alignments assert no plaintext identity.
Load/validate the complete 1,036-symbol data/corpus.json and record exact hashes.
Coordinates remain zero-based, header-inclusive, half-open.

## Algorithm, falsifier, and fixed budgets

Keep v1's exhaustive lexicographic 82^3 slope enumeration, gauge, observed-edge
spanning forest, exact modular linear elimination and forced-collision test.
Reuse that small NEW experiment's numerical helpers, hash-pinning the imported
source; no legacy workspace is an executable dependency.

Replace complete Cartesian free-variable assignment with exact backtracking.
Choose a fixed free-variable order greedily by how many additional active-label
forms become fully determined, then total label influence, then lowest index.
After each partial assignment, evaluate newly determined labels and prune if
they collide with any earlier determined label or each other. Such a branch
cannot extend to a bijection. Try each variable's values 0..82 in order. This
is exact pruning, not a change to the mathematical model. Fill unused labels
with remaining unused field values only after all active labels are distinct.

Per fit: all 551,368 slope triples at most; 1,000,000 partial branch-value tests
(including invalid/pruned candidates), 180 wall-clock seconds, batch size 4096.
Record rejection coverage and partial-node counts. A reached node/time budget
means UNKNOWN. EXCLUDED requires every slope exactly rejected, no unresolved
branch and no budget stop. A returned complete bijection must replay all edges.

## Calibration before fitting real data

- Repeat all 64 p=5 oracle cases from v1 and additionally 64 fresh cases (32
  arbitrary and 32 planted). Require exact agreement with exhaustive feasibility.
- Recover the four earlier dense plants and four fresh dense plants, fitting
  only the first two-thirds of each relation and freezing the first returned
  key before suffix prediction. Require 8/8 exact suffix predictions.
- Recover all eight earlier sparse full-length plants, including v1's exposed
  failure at seed 2026102904, and eight fresh sparse plants. Preserve window
  overlaps, lengths, no adjacent doubles, and full alphabet. Require 16/16
  directly replayed bijections. These older examples are explicitly exposed
  diagnostic calibration, not independent discovery. Fresh fixed seeds are
  chosen before executing v2: dense base SEED+1100, sparse base SEED+1200,
  with SEED=2026102703. The generator and gate are otherwise unchanged.
- Stop before real fitting if any gate fails. Record failure, not exclusion.

## Real evaluation and controls

Only after the gate passes, apply the SAME solver/model/branch/slope/time budgets
to the real full-window relations, one global random relabeling, and eight
per-panel specificity controls with exactly v1's seeds and fixed opening labels.
They preserve all within-panel repeats/equalities, adjacent-double properties,
selected isomorphs and overlapping dependencies, and shared literal openings;
not every other cross-panel literal match is preserved. No significance claim
or positive discovery criterion is based on their rejection frequency.

Real fitting uses all named window cells. The entire corpus and alignments have
previously been inspected. No real holdout or frozen predictive success exists;
only synthetic gate predictions are frozen. A witness is compatibility, not a
historical cipher key. No plaintext or encryption schedule is supplied.

Independently replay any witness from original source coordinates. Independently
verify any claimed complete exclusion with a different DFS tree and determinant/
Cramer's-rule field analysis (possibly on the largest component: its exclusion
alone suffices). If that verification is pending, do not claim a verified affine
exclusion. Preserve v1/N02 outcomes. Stop after the fixed run and audit; append
a new ledger record. No post-hoc expansion of windows, slopes, or gates.
