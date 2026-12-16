# N680: full F9 dependencies of the eight fixed-line symbols

Frozen before target, 2026-11-12. Continue the same conditional AGL(2,9)
grid81 plus two separate extras and four corrected trimmed read-head words
as N674--N679. Neither the mechanism nor those plaintext/input equalities
is established. Reversibility is required: every map is an invertible affine
permutation. The full corpus is data/corpus.json, 1036 previously inspected
symbols. Coordinates are zero-based, header-inclusive, half-open; the exact
four raw windows and extraction are frozen in N679 run.py. The 68-symbol
component lies entirely in the grid, and its eight known stutter-fixed
labels 13,19,21,42,44,47,49,70 must lie on one F9 line.

N679 propagated only their five F3 plane dependencies and rejected 12/840
structures. This test instead uses all six F9 affine dependencies of the
eight points on the line: the kernel of [constant; line_coordinate], a 2x8
matrix over F9=F3[i], i^2=2. Normalize the first two coordinates to 0,1;
there are 7P6=5040 assignments. Quotient the global field automorphism
x -> x^3, which fixes both anchors and commutes with every partial label
map. Its action is free here, leaving 2520 exhaustive candidate structures.
This is a stronger intrinsic condition of the existing F9 model, not an
arbitrary alternative-field or dependency-seed sweep.

Embed each six-row relation space on the full 68-symbol component and take
the least span closed under domain-supported relations transported through
all four partial maps and inverses. If e_a-e_b is derived for distinct labels,
the candidate is impossible. A noncolliding fixed point is unexcluded only:
it need not have an injective two-coordinate embedding, four invertible
maps, a cipher key, or meaningful plaintext. Rejecting all 2520 would exclude
only this exact model/hypothesis conjunction. No broader affine/deck claim.

Calibration before target: compare native F9 elimination with a different
F3 realification (twice as many variables) on 24 fresh tiny systems, including
full vector-space oracles on 12 systems of size 2 or 3; negative full S8
cycle/transposition action; reuse all eight exposed N674 known-F9-coordinate
fixtures and verify the true six-row line kernels survive and annihilate
their actual coordinates. Independently check all 5040 placements and the
2520 two-element field-automorphism orbits. These are exact soundness and
completeness checks, not statistical controls or blind full-key recovery.

Use the same exact closure for every candidate, 600 seconds checked between
cases, finite rank growth at most 69 rounds per candidate. JIT/calibration
time excluded. Unstarted/timeout cases are UNKNOWN. This is Numba finite
algebra, not CP-SAT. Save every terminal basis/history/collision and input,
code/helper/fixture/parameter/result hashes. Independent standard-library
audit uses F3 bitset elimination of forbidden coordinates on realified
relations; native uses F9 coefficient-nullspace intersections. Compare full
final spaces and histories, with collision detection restricted to complete
symbol equalities, never equality of just unrelated real/imaginary columns.

All data previously exposed, no held-out prediction, language, crib, p-value
or solved-key claim. Do not change the model after seeing target outcomes.
