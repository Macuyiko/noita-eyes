# Fixed-line transport leaves the affine9x9 candidate unresolved

The exact incidence closure reaches a fixed point with74 proof steps,
72 maximal retained sets and largest set size8. No ten-point line is
forced. This is neither an affine embedding nor a cipher witness. It
does not justify extra runtime: the registered inference has saturated.

The conditional candidate is a common conjugate of AGL(2,9) on81 labels,
with two separate exceptional labels, for the four corrected trimmed
repeated-input hypotheses. The known connected component has68 labels.
The stutter fixes eight labels in it and has the path51->26->20, so is
nonidentity. In this candidate, eight fixed points force a fixed line.
The eight labels are13,19,21,42,44,47,49,70. All derived collinear subsets
come from transport under the four partial bijections and their inverses,
or merging two subsets sharing two distinct points.

Sixteen synthetic F9^2 affine plants complete without false rejection;
their supplied coordinates verify every derived set is collinear, with
maximum line size9. They require2470..6602 proof steps each. A deliberately
inconsistent ten-point fixture is rejected. Sixteen global relabelings
preserve the target result; these are symmetry checks, not null controls
or independent evidence. Control checks use the producer's finite-field
geometry. The separate audit.py independently rebuilds the target maps
from all1036 corpus symbols and replays every target proof step, plus
the negative, and checks exact terminal closure of the retained target
sets. It does not independently regenerate the synthetic control traces.

This tests a new fixed-line incidence restriction rather than extending
N310's exhausted word search or N376's six-point dependency enumeration.
Those results and their broader AGL(4,3) scope remain unchanged. There is
no full-history fit, key recovery, plaintext mapping, or language claim.
Further work would need a different identifying constraint or a concrete
short update/readout rule; more iterations of this closure add nothing.

All data/windows previously exposed, no holdout. Coordinates zero-based,
header-inclusive, half-open. Model, falsifier, finite budget, controls and
recovery boundary were fixed in PLAN.md before execution. No target
parameter fitting or search selection occurred. Input/code/plan hashes
are in result.json; receipt SHA256:
`523a3bac992d27f975b93d2928be4a777f5ce568dc695ce77b7bb6b04e4123c3`.
