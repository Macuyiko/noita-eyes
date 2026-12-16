# Common hidden 83-cycle: preregistered bounded test

## Model and scope

For ciphertext labels c in 0..82, a single unknown bijection q maps labels to
Z/83Z. For each of three registered window relations r, every aligned pair
(a,b) obeys q(b)-q(a)=d_r mod 83, with an unknown constant d_r. This is exactly
the restriction of powers of one common 83-cycle, under arbitrary relabeling.
It is reversible, but it is **not a complete encryption model** and asserts no
plaintext equalities. Failure does not exclude other cycles, affine groups,
changing offsets within a window, dynamic alphabets, or the deck family.

Use these already-published, previously inspected ciphertext windows:

- E2[39:71] -> E2[74:106] (32 cells).
- E4[57:90] -> E5[58:91] (33 cells).
- E4[68:102] -> W4[71:105] (34 cells).

They are the first maximal representative of each panel-pair family in
data/relations.json. Nested windows are not replications. The additional
E4[68:98] -> E5[69:99] relation is excluded from this primary scope because
the old inventory already reports a map-change seam; combining both would
confound the group test with failure of a single constant map. This choice is
made before executing the new test, not after evaluation.

The sole analysis corpus is data/corpus.json; load and validate all 1,036
symbols. Record its byte hash, relation-file hash, and script/protocol hashes.
Coordinates are zero-based, header-inclusive, half-open.

## Falsifier and exact certificate

Build homogeneous linear equations over the prime field. If they force
q(a)=q(b) for distinct labels, the bijection is impossible. Return a linear
combination of the original equations equal to q(a)-q(b)=0 and verify it by
independent direct summation. No unobserved map entries are ever filled.

Absence of this obstruction is NOT proof of compatibility. Try at most 1,024
seeded nullspace assignments for an actual bijection. A found witness proves
only compatibility; otherwise report UNKNOWN, never exclusion.

## Evaluation and exposure

The first floor(2L/3) cells of each listed relation are training; the remaining
cells are retrospective evaluation. Freeze a found training key before testing
those suffix cells. If training is excluded or UNKNOWN, no predictive success
can be claimed. Full-window algebra is a separate descriptive diagnostic and
must not be used to repair a failed prediction. All this corpus, including the
alignments, has been inspected previously. No blind historical holdout exists.

## Recovery and controls

- Compare the algebraic falsifier against exhaustive bijections on 32 planted
  and 32 arbitrary small-field (p=5) cases. An exclusion must never reject an
  exhaustively compatible instance.
- Recover 16 dense planted p=83 keys from the same two-thirds split, with
  frozen suffix predictions. Exact recovery is defined up to affine gauge.
- Generate 16 full-length planted corpora with the same selected windows and
  their overlapping dependency structure. Verify the planted key and require
  no false algebraic exclusion. Sparse search UNKNOWN remains UNKNOWN; this
  is not a promise that bounded sampling recovers every compatible key.
- Global label permutation is an invariance check, not a significance control.
- Run 32 per-panel label-permutation specificity controls, preserving every
  within-panel equality/repeat and the isomorphism of every selected window.
  Fix all labels appearing in the shared E1/W1/E2[1:25] literal prefix and fix
  66 and 5 in every panel. Thus shared opening contexts, panel lengths,
  adjacency properties and overlapping-window dependencies survive. Other
  cross-panel literal matches need not survive; these controls are a limited
  sensitivity diagnostic, NOT a p-value or positive discovery criterion.
  Apply precisely the same split, algebra and 1,024-sample budget to each.

## Budget and interpretation

One model, three fixed windows, no hyperparameter tuning; 32 small-field cases
per class, 16 dense and 16 sparse plants, 32 specificity controls, one global
invariance check. Standard library only, outside the baseline core. Stop after
this test and audit. Record command, exact scope, witness/certificate hashes,
and limitations in results and ledger.csv. Neither a fit nor exclusion solves
the puzzle. Prior work: ledger H01 and section B of the hash-indexed historical
NEW_MECHANISM_PRIOR_ART_20261024.md identify invalid partial-map power tests;
the present test uses only observed pairs and explicit modular certificates.
