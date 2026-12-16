# Bound the number of skipped landings on tied transitions

Use N942 landing-skip dynamics on an arbitrary 83-label ring
and an arbitrary globally unambiguous codebook. Analyze all 93
N933 inside-window equalities. A literal triple uses the same
mode wherever repeated. Scan all emitted cells to identify forced
ordinary modes, namely an immediate return or an ordered endpoint
pair that occurs with different middle labels. Such a pair cannot
land-skip under a global doubling-independent codebook.

For each mode assignment on the ties, normalize its endpoint
rank difference by one for ordinary and by two for a skipped
landing. Equal normalized differences enforce an input tie.
Every selected skip needs a midpoint equation as well. Use only
these linear conditions modulo 83 and distinct ranks. A collision
certificate identifies rows that force two labels to share a
rank. Any superset of the current skip set that repairs the
certificate must change one of those tie-row modes. Branch
only on the available literal triples in those rows.

Run iterative bounds from zero through four distinct skipped
triples participating in the ties. Stop at first surviving
linear system, or after exhausting all four, or at 45 seconds
per case. A survivor is a relaxation result. A lower bound must
have an independently verified complete collision proof for
all smaller tested caps. No end-to-end arbitrary-key fit.

Use both full exposed N942 controls and the full Eyes, same
scope and budget. Verify control skip modes and rank equations
directly from the physical codec. Reconstruct every proof
certificate using raw triples. Hash data, code and keys.
Coordinates are zero-based, header-inclusive and half-open.
