# No quinary grid can realize the four-map coordinate model

Use H1, H3, H5 and the E1/W1 stutter map from N1083. The
data are the observed partial bijections. Their interpretation
as restrictions of full permutations of a common keyed eye
alphabet is a separate hypothesis. Full or first-cell-trimmed
versions are tested. Neither policy uses the disputed W1/E2 +10
entry cell. The four untrimmed maps connect 62 labels and the
trimmed maps connect 60. All observed labels in that component
must belong to a single orbit under the proposed full actions.

## Full actions preserving each of the three dropped-coordinate relations

There are at most 25 lines parallel to any axis of the quinary
grid. A transitive orbit of more than 50 cells has at least
three orbit points on every nonempty axis line, since within
each axis the line sizes on an orbit are equal. In a slice
with one coordinate fixed, the other two line relations give
a bipartite graph with at most five vertices on each side.
Every occupied row and column has degree at least three.
Two disconnected nonempty components would each require
three rows and columns, so every occupied slice is connected.
Thus a full action preserving each of the three line relations
also preserves equality of each individual coordinate on the
orbit. This deduction does not assume a Cartesian support,
and includes unseen symbols.

For any one coordinate, each observed partial bijection
can transport equality of that coordinate forward and
backward. Assume two specified labels share it. Close these
pair implications under transport and transitivity. If an
equivalence class grows larger than 25 labels, the assumed
coordinate equality is impossible for that pair.

Under both full and trimmed policies, all pairs among
**13, 16, 19, 20, 49, 54** force such an overflow. These
six labels must all take distinct values on one coordinate.
There are only five possible values. This excludes the joint
four-map model on any subset of the 125-point grid, regardless
of how many symbols remain unseen. The same proof method
finds no contradiction for a proper subset of these four maps.
It retains a contradiction for 48 of 87 distinct mapped-pair
deletions in the full policy and 46 of 85 in the trimmed
policy. These are scoped sensitivity checks.

## Coordinate transport with axis swaps allowed

Separately permit each map to send a coordinate to a different
axis, provided equality of that coordinate is transported
to equality on its image axis. This is an explicit assumption
of coordinate transport. The preceding derivation from
three individually preserved line relations is separate.
For the four core maps, enumerate all axis assignments
modulo renaming the three axes. Of 251 representatives,
235 remain after the typed pair-closure test. Add the W1
self-repeat map and test all 1,330 surviving assignments
with its extra axis choice after symmetry reduction. Every
assignment forces a six-label contradiction in at least
one axis. Both full and trimmed policies give the same
counts. Only five passage maps are needed in this model.

The finite budgets comprise the exact single-pair closures,
the four-map subsets and individual map-edge deletions, and
the four- and five-map axis assignments. No native solver
or time cap affects the exclusions. Three transitive grid
controls with 80, 100, and 125 points pass, as does a
125-point control with a nontrivial axis swap. The independent
audit reconstructs observed maps and typed pair components,
checks all chosen contradiction cliques, and verifies full
axis-assignment coverage. It checks 2,790 cliques and
23,252 distinct overflow closures within them.

The sole target is data/corpus.json with all 1,036 symbols
loaded. The aligned cells have all been examined previously.
Coordinates are zero-based, header-inclusive and half-open.
The result excludes these coordinate models under the map
premises. It supplies no historical chart, plaintext or
claim that any one alignment must be interpreted as a
full permutation.
