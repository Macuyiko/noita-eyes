# Degree-only shared-card inference is feasible but too weak

Both actual policies admit a78-vertex22-regular relation graph preserving
the selected partial maps and inclusion. The solver completes in less than
one second per graph. Neither returned graph represents unordered pairs
of thirteen cards. This does not repair any earlier full embedding gate,
establish a pair-readout witness, or exclude the pair-readout model.

The three fresh physical plants also admit fitted relation graphs in less
than one second, and all three fitted graphs likewise fail the card-graph
test. Thus satisfying degrees and map-invariance alone does not recover
the desired relation even on the positive fixtures. This degree-only
approach is stopped as planned; no post-selection graph repair is reported.

The exact solver uses one Boolean variable per map-forced class of unordered
eye-pair relations, unknown inclusion of78 eyes, degree22 for included eyes,
zero for auxiliaries, and inclusion preservation under every map. There are
2288 relation classes for main trimmed maps and2137 with full Caboose.
These are variable counts, not entropy or numbers of feasible solutions.
The representation is a necessary relaxation of the full endpoint model.

## Explicit failures of the fitted graphs

In a true thirteen-card pair graph, adjacent vertices have exactly11 common
neighbors and nonadjacent vertices have exactly4. In the fitted main graph,
eye labels0 and1 are nonadjacent but have9 common neighbors. The full-policy
fit gives the same nonadjacent labels8 common neighbors. These witnesses
describe the returned candidate graphs, not a directly observed relationship
between the actual eyes. Full histograms are retained in degree.json.

The direct graph.py recognizer fails on every fitted graph, including all
three plants. The independent standard-library checker verifies the exact
degree counts, all pair-map equivalences without compression, inclusion,
raw corpus coordinates and explicit common-neighbor mismatches. It also
enumerates all12-edge graphs on the tiny six-vertex included sets, rather
than using the producer's complement-matching enumeration. All32 tiny
feasibility decisions agree. The physical plants' true card-pair relations
are independently checked as valid positives alongside their wrong fitted
graphs. No solver timeout or false exclusion occurs in this experiment.

This result identifies the missing information: the special geometry of
a card-pair graph is doing essential work beyond regular degree and partial
map consistency. A subsequent complete test would need that structure in
its inference, and successful blind calibration. The current result supplies
neither a reason to prefer this construction nor a reason to reject it.

Commands: degree.py with uv ortools, degree_audit.py with standard-library
Python. Exact input/code/plan hashes and witnesses are in degree.json and
degree_audit.json. Full1036-symbol sole corpus loaded, all previously exposed.
Coordinates remain zero-based, header-inclusive, half-open for intervals.
No plaintext, language, recovered key, prediction or significance claim.
