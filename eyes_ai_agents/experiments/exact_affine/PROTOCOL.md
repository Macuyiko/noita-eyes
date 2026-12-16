# Exact common-affine field search: preregistered scope and budget

## Model, input, and falsifier

The same three fixed relations as N01/N02 must obey

    q(right) = a_r*q(left) + b_r (mod 83), a_r != 0,

with one bijection q on all 83 labels. The windows are
E2[39:71]->E2[74:106], E4[57:90]->E5[58:91], and
E4[68:102]->W4[71:105]. They are previously inspected ciphertext relations,
not asserted plaintext equalities. No seam expansion or window selection is
allowed. This is reversible, but is not a complete encryption model.

Load the entire validated data/corpus.json (1,036 symbols). Record byte hashes
of the corpus, relations, protocol, implementation and every produced key.
All coordinates are zero-based, header-inclusive, half-open. The proposed
common-affine action is falsified only by complete finite-field elimination
with injectivity accounted for, not by a timeout or failed random recovery.

## Exact algorithm and gauge

Enumerate all 82^3=551,368 nonzero slope triples in lexicographic order. For
fixed slopes, every observed edge is linear in q and the three intercepts.
Choose the first nonloop observed edge (u,v,r). Since q is bijective, an affine
change of coordinates can normalize q(u)=0 and q(v)=1, so b_r=1 without loss
of any feasible solution. A spanning forest expresses every active label as
an affine-linear form in the other two intercepts and one root variable for
each additional connected component. Nontree edges supply linear constraints.
There is no identity filling or other completion of unobserved relation edges.

Use exact integer modular arithmetic, with NumPy only for batching. Eliminate
the linear constraints; reject inconsistent systems. Otherwise derive all
active-label affine forms in the remaining free variables. Identical forms
for distinct labels are an exact forced collision. Exhaustively enumerate
remaining assignments within the fixed budget, checking all active labels for
distinctness. Unused labels are filled deterministically with the unused field
values, not independently randomly sampled. A returned key must be a complete
bijection and must directly replay every supplied edge.

Per fit: at most all slope triples, at most 1,000,000 free-variable assignments
in total, and at most 180 wall-clock seconds. Stop at the first fully replayed
witness. If an assignment or time limit leaves any case unsettled, return
UNKNOWN. EXCLUDED requires every slope triple to be exactly rejected with no
unresolved assignment or budget stop. Track exact rejection counts and coverage.
Batch size 4096 affects only execution, not model fitting or candidate order.

## Calibration gate and controls

Before real-data fitting:

- Compare against exhaustive conjugacies at p=5 on 32 arbitrary partial-bijection
  cases and 32 planted cases. Require matching feasibility status, valid keys,
  and no UNKNOWN at this tiny size.
- Recover four dense p=83 planted keys using only the first two-thirds of each
  planted relation, freeze the returned key, and predict all remaining cells.
  Require 4/4 compatibility and exact suffix predictions.
- Recover eight full-length p=83 planted corpora with the same selected windows,
  source overlaps, lengths, no adjacent doubles and full observed alphabet.
  Require 8/8 directly replayed bijective keys (not necessarily a unique hidden
  gauge on unobserved labels). If this gate fails, do not claim a real exclusion;
  record the capability failure, not an excluded cipher family.

After the gate, use the identical slope/assignment/time budgets on the real
relations, one global label-permutation invariance check, and eight per-panel
label-permutation specificity controls. Fix every symbol in E1[1:25] plus 66
and 5 in each per-panel permutation, preserving literal common openings,
within-panel equality/repeats, adjacency and all selected isomorphs/overlaps.
Other cross-panel literal matches need not survive; control counts are not a
p-value or affirmative source evidence. No hyperparameter or window refitting.

## Evaluation and verification

Real-data fitting uses all cells in the three named windows: there is no
untouched real evaluation split and no real predictive success may be claimed
from it. The entire corpus and these alignments have been inspected already.
The only frozen predictive recovery gate is synthetic and is labeled as such.
A witness proves compatibility only. Independently replay a witness using the
original source coordinates and no solver imports. An exhaustive exclusion
requires a second implementation/verification of the field elimination, not
just the solver's success flag; if that cannot be verified, record it as pending.

Use a different spanning-tree construction and independent two-variable
determinant/Cramer's-rule checks on the largest connected component when
possible: impossibility even on that subset is sufficient. Smaller components
may not be silently discarded from a compatibility witness. Tiny exhaustive
calibration must corroborate the generic forest solver.

Stop after these checks and record exact scope, commands, hashes, recovery,
controls, limitations and solver status in results and ledger.csv. No result
here supplies plaintext, an encryption schedule, or a complete solution. This
is a new exact test motivated by N02's UNKNOWN; it does not rewrite that result.
