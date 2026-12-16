# N674: six fixed-point choices excluded, affine family still open

All90 fixed-axis cases completed:6 capacity contradictions,84 terminal
necessary-consistency cases, zero UNKNOWN/unstarted. All23 exceptional pairs
still have a surviving case. No affine coordinate embedding, physical cipher,
key, plaintext or language is established.

Model-conditional deduction: under the AGL(2,9)-on81 plus separate2-position
action and the four corrected trimmed word hypotheses, the stutter must move
symbol labels6,16,37,57,62,77. These six movements were not explicit edges in
the observed partial stutter. This is a restriction on that hypothetical
relative permutation, not six observed ciphertext correspondences or plaintext
characters. It does not apply automatically to the broader AGL(4,3) candidate.

## Complete case split

The observed partial stutter fixes ten labels; eight are in the68-label
component, so belong to the81-point grid. A nonidentity affine map of F9^2
fixing eight points has a fixed line, exactly nine grid points. At least one
exceptional position is among the ten observed fixed labels. A permutation of
two positions fixing either fixes both, so global stutter fixed count is11.

Enumerating all3403 exceptional pairs under partial-map invariance gives the
same23 pairs as N626. For22 pairs, nine grid fixed points are already known.
For pair{14,48}, eight are known; the ninth can be any of68 grid labels outside
the ten observed fixed labels and five known moved-edge endpoints. Thus90
exhaustive cases. In each, add forced stutter self-edges for the complete axis,
remove exceptional positions, recompute inverses, and apply the unchanged N626
line/parallel transport rules. These added entries/seeds are new information
relative to the prior saturated eight-point test, not more closure iterations.

Six cases fail, all for exceptional pair{14,48}, with ninth point6,16,37,57,62
or77. Five force ten collinear points. The point16 case forces fourteen:
13,16,19,21,22,23,30,42,44,47,49,61,70,72. A line has only nine points, giving
a23-record certificate for that case. The pair{14,48} retains62 ninth-point
choices. Each other exceptional pair retains its single complete-axis case.
These six labels lie outside the global fixed set in every remaining case,
which establishes the additional conditional nonfixed labels stated above.

Remaining fixed points are not an embedding or proof of compatibility. All
cases reached fixed points/certificates within their20000-record cap; actual
batch about0.32 seconds versus600 wall-second batch limit. No native optimizer,
fitting/selection budget, statistical p-value, unseen forecast or key fit.

## Checks and scope

Eight fresh known F9^2 fixtures alternate shear/order4 rank-one stutters and
missing-grid/missing-extra fixed points. The true pair/axis is present in every
enumerated partition; the same capped closure on that branch has no false
rejection. These are soundness fixtures, not statistical controls. Independent
audit verifies their partial maps are affine using three noncollinear point
images, checks all derived collinearity/parallel claims against coordinates,
and replays2665 control proof records. Two existing negative certificates are
independently replayed. No synthetic geometry is inferred from target data.

Audit imports no producer. It rederives target maps, independently enumerates
the partition via connected components, verifies every forced self-edge and all
8864 target proof records, and checks exact terminal closure for all84 survivors.
PASS. Prior negative hashes are recorded in audit.json. Target corpus remains
all1036 cells. All inputs/windows already exposed; no untouched split.

Raw coordinates zero-based/header-inclusive/half-open. Four L-cell windows use
only offsets1..L-1: E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105], E1[33:50]~W1[33:50]. Equal input/read-head words
are hypotheses, not observations. No language or input alphabet size selected.

SHA256:

- Corpus:6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276
- Receipt:f86683204024f23b79813f5cd0c7b83002b70b6c85fa36da668ab298c69a7f89
- Audit code:37c1c9ab60bc09a8d64a45569e1186b78f3d92d5f9744bb501b24b755288591b

Receipt pins corpus/frozen helpers/prior exceptional list/plan/producer and all
fresh controls, cases and target proofs. Standard-library audit:

```text
uv run --no-project python -B experiments/affine_axis_completion/audit.py
```
