# Test each repeat as one clock power

Use an arbitrary fixed permutation of 83 positions and a
shared reset deck. Test H1, H2, H3 and H5 separately, never
as a joint plaintext policy. If two cells select the same
head code, their labels are related by the clock power
given by the difference in raw positions. A connected
component of these constraints fixes relative positions in
one orbit, up to its length and a cyclic translation.

For each complete window and for every deletion of one or
two cell equalities, compute a necessary head-count bound.
Each component requires an orbit length compatible with
all edges and distinct labels, and its occurrence residues
force a number of heads at that length. For the six largest
components by label count then label order, consider every
pair. Either they share a longer orbit with disjoint rank
placements, or occupy two different orbits. Compute the
least required head count for each alternative. Use N1230
single-orbit bounds through length 22 and N1229 at 83.
At other lengths use the length-th smallest occurrence
residue count as a relaxed per-orbit bound. Bound the cost
of unassigned positions by partition dynamic programming.

Report both arbitrary cycles and a single 83-cycle, full
raw 0 and raw 1 reset framings. A 53-head family remains
plausible only if every applicable lower bound permits it.
The calculation does not fit a chart or assert equal
plaintext. All target cells were exposed. Validate relative
positions on explicit small permutations, plus a mixed
physical control. Record exact bounds and their scopes.
