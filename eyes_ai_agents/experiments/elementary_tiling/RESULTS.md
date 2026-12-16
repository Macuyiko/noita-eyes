# The staggered glyph geometry forces the elementary tiling

Use the displayed staggered grid documented in N266.
A glyph at row r and column c has mesh coordinates
(2c + r mod 2, r). An elementary triangle consists of
two horizontal nearest neighbors and their midpoint in
an adjacent row. Either orientation is allowed, including
triangles that cross a conventional row-pair boundary.
No wrapping or missing glyph is allowed.

The only target is the full 1,036-symbol data/corpus.json.
The pinned raw rows supply the glyph geometry. We check
that they agree with all 3,108 glyph directions recovered
from the canonical symbols. Every target cell was already
exposed. Trigram positions are zero-based and include
the possible header. Glyph positions are zero-based
row and column coordinates.

## An exact geometric result on all nine panels

Enumerate elementary faces as cliques of three nearest
neighbors. In the exact-cover problem, any uncovered
glyph belonging to only one remaining face forces that
face. Remove its glyphs and all intersecting faces.
This determines all 1,036 triangles across the nine
panels and recovers the conventional tiling exactly.
The check does not use glyph directions, a numerical
range, adjacency counts or presumed plaintext
alignments. Each step of the certificate records its
forced glyph and chosen face.

This rules out a different partition into disjoint
elementary triangles under the recorded geometry.
It does not choose a traversal, a digit convention,
or the intended cipher. N230 tested numerical
conventions for the conventional traversal separately.

## What changes when longer triangles are allowed?

Allow either elementary triangles or triangles with
twice the side length, using the same upright and
inverted digit order. Use a fixed scan by upper row
and horizontal centroid. In each test, freeze the
first strip and all six panels involved in the eight
N1098 alignments. The movable panels are W2, E3 and W3.
Consequently the common openings and all those
registered alignments are preserved by construction.

For each movable panel there is an alternative that
changes exactly four triangles, keeps every symbol in
0 through 82, preserves the collective full alphabet,
and has no adjacent doubles. An independent exhaustive
trade check rules out changing fewer than four
triangles on any of these panels, even ignoring
glyph directions. This is a geometric sensitivity
result rather than a competing decipherment.

Adding the canonical symbol histogram rules out the
alternatives in all three individual panels. It also
rules them out when all three panels can change jointly
and only their pooled histogram must match. The
independent SAT formulation accepts the conventional
cover before imposing the requirement for at least
one changed face. Then all four negative cases have
checked DRUP proofs. The CP-SAT budget was 12 seconds
and 16 workers per case. The proof-producing
histogram tests used a 22-second search cap and a
60-second verification cap.

The audit independently reconstructs the geometry,
triangular cliques and original digit triples. It
verifies all three longer-triangle witnesses and binds
the inputs, code, solver artifacts and checked proofs.
No alternative corpus replaces the canonical corpus.
There is no recovered key or plaintext.
