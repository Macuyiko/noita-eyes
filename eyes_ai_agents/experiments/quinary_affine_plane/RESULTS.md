# Affine mixing on the five-direction eye grid

Assume the selected passage maps extend to affine permutations
of an injective chart in three-dimensional space over F5. Full
and first-cell-trimmed policies are tested separately. The sole
target is data/corpus.json with all 1,036 cells loaded. Coordinates
are zero-based, header-inclusive and half-open. The maps are
previously exposed and their full-permutation interpretation
remains a hypothesis.

## A complete 83-symbol alphabet is impossible

The first eight N1084 maps connect 80 observed labels in either
policy. This does not use the disputed W1/E2 +10 entry pair.
The order of the full affine group is
125 × 124 × 120 × 100 = 186,000,000. Orbit sizes divide its
order, so a full invariant 83-symbol alphabet would have an
80-symbol orbit. The centroid of the entire alphabet is fixed
because 83 is invertible modulo five. Translate it to the
origin to make the actions linear.

Project the 80-symbol orbit onto one-dimensional subspaces.
The number of orbit vectors on each occupied subspace is
constant and divides four, since its stabilizer acts by
nonzero scalar multiplication. With only 31 projective
points, this gives a 20-point projective orbit.

For each i from 0 to 6, let n_i count lines with i points
outside the projective orbit. Every line has six points.
Count lines, incidences and pairs of outside points, and
require (6-i)n_i divisible by 20 by transitivity. The unique
inventory is (0,4,25,0,0,0,2). The 11 outside points are
therefore the union of two full lines.

The two corresponding linear planes must be permuted as
a pair. In coordinates x,y,z the 80 symbols are exactly
the points with x and y both nonzero. Every full action
therefore preserves equality of x and y up to interchange.
Each coordinate has four values and at most 20 points for
each value. Enumerate all 256 assignments of a possible
interchange to the eight maps. For each assignment, transport
typed pair equalities and close them transitively. All 256
cases in each framing force five labels to have distinct
values on an axis with four values. The independent audit
replays all 512 contradictions. A transitive 80-point control
with a plane swap remains feasible.

## Where a larger alphabet could help

For a main orbit of at least 80, divisibility initially
allows 80, 93, 96, 100, 120, 124, 125. An orbit of 93 fixes
its own centroid. It would have three nonzero vectors per
projective point, which cannot divide four. An orbit of
96 also fixes its centroid. Its 24 occupied projective
points have outside-line inventory (0,24,6,0,0,0,1).
The outside is one line plus one point off it, both invariant.
Thus the action preserves a two-dimensional subspace and a
complementary one-dimensional subspace. The scalar coordinate
on the latter has four nonzero values on the orbit, with
24 vectors at each value. N1087's four-map six-label
contradiction already excludes this preserved coordinate,
even at capacity 25.

The resulting orbit sizes surviving these tests are 80,
100, 120, 124 and 125. Size 80 is excluded when the alphabet
has a fixed centroid, including exactly 83 symbols. If the
untrimmed +10 map is included and connects 82 labels, the
main orbit must be at least 100 even allowing unseen symbols.
This is a necessary bound on the affine model, not a proof
that a 100-symbol chart fits.

## Local affine chart constraints

The nonidentity stutter has ten fixed labels, which force
a fixed plane. Conjugate it by H5. The two fixed planes
are distinct because the first fixes 19 and the conjugate
moves it. Both contain 13, 47 and 49, so those three
labels are collinear. Transport yields six forced triples
in the four-map trimmed policy, and nine across eight maps.
A finite census over the stutter displacement ratios and
line ratio propagates affine dependencies and plane
memberships without finding a separate local contradiction.

The 16-worker chart search recovered a supplied generating
chart in a physical positive control. The 15-second blind
control and all seven 10-second target branches hit their
caps in active search. They supply no native exclusions.
The results above instead follow from orbit and equality
certificates. The audit recomputes the line inventories,
verifies raw collinearity witnesses and replays the
positive affine fit. No key or plaintext is established.
