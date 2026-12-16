# N679: exhaustive intrinsic F3 plane dependencies

Frozen before target evaluation, 2026-11-12. The corpus and all four windows
have been inspected previously; this is retrospective model falsification.

Model: one common labeling of 81 symbols by F9^2 and two separate extra
symbols. Four corrected trimmed read-head/input-word hypotheses yield four
partial invertible affine maps. This is not an established cipher mechanism
or a claim that these passages have equal plaintext. All maps and inverses
must preserve every affine F3 dependence supported in their observed domain.
The main connected component has 68 symbols, hence contains no extra symbol.
The eight fixed symbols 13,19,21,42,44,47,49,70 in that component belong to
the stutter's nine-point F9 fixed line, which is a two-dimensional F3 plane.
The stutter is nonidentity because it has observed moved points.

Enumerate all plane structures on these eight labeled points. Normalize the
first two to (0,0),(1,0), enumerate the remaining 7P6=5040 injections, and
quotient by the six affine transformations fixing those first two positions.
This gives 840 structures. For each, embed all five independent affine
dependencies (kernel of the 3x8 constant/x/y matrix) in the 68-symbol space.
Close under all eight partial maps by intersecting the current relation
space with each domain, transporting it, and taking the linear span over F3.
The rank increases finitely. A derived e_i-e_j for different labels falsifies
that plane structure. A noncolliding fixed point is only an unexcluded
necessary condition, not a joint embedding, cipher witness, key or plaintext.
Only rejecting all 840 would exclude this exact model/hypothesis conjunction;
the fixed-line dimension argument does not transfer to general AGL(4,3).

Raw coordinates are zero-based, header-inclusive and half-open. Sole corpus:
data/corpus.json, all 1036 symbols. Direct pairs use offsets 1..L-1 in windows
(E2,39,E2,74,32), (E4,57,E5,58,33), (E4,68,W4,71,34),
(E1,33,W1,33,17). No body-coordinate substitution or silently shortened input.
No ninth-point or extra-pair guess is needed for this necessary condition.

Calibration before target: check all 5040 normalized placements and their
840 distinct kernel spaces; compare native and independent closure against
explicit full-vector span/domain propagation on 24 fresh tiny F3 systems;
use a full eight-cycle plus transposition as an incompatible S8 action on
an eight-point plane; reuse all eight exposed N674 known-coordinate affine
fixtures, select eight genuine axis labels, and verify that the true plane's
dependencies survive and annihilate the known F3 coordinates after closure.
These exact algebra/soundness controls are not statistical nulls or blind
full-cipher key recovery. Every target candidate receives the same algorithm.

Budget: exhaustive 840-case batch with 600 seconds checked between cases;
native finite closure has at most 69 rounds. JIT and control time excluded
from target timing. Incomplete cases are UNKNOWN, never exclusions. Native
Numba numerical elimination is not CP-SAT; no presolve/worker setting applies.
Independent Python bitset elimination directly removes forbidden coordinates,
whereas native algebra solves a coefficient nullspace. Recompute the complete
least closure and verify every saved basis/history/collision independently.

This revisits N376 for a new identifying constraint: all five dependencies
forced by the eight-point fixed plane, not another arbitrary single seed or
field/dimension sweep. N678 explicitly identifies this as a new useful test.
No untouched evaluation split exists and no prediction is claimed. Save exact
corpus, code, dependency, fixture and result hashes; the enumerated row spaces
are model parameters, not a recovered key. No language or crib fitting.
