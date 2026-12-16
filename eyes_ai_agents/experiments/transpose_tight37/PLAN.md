# Is a37-card input alphabet geometrically possible in the moving-circle model?

User explicitly noted37is plausible (letters/digits/space); do not treat26as
established. N255's moving-circle model is unchanged. Test37as a live candidate,
not a reason to discard the model. Both first-cell framings retained, no new
source, shift, reset or card-update variants.

Atlambda2,N255actual assignment optimumD=157=83+2*37. Thus any true key with
support<=37 must have exactly37input cards and46non-input cards; its true hole
cycle plus37selfloops is an OPTIMAL assignment. With a certified optimal dual,
every used edge must have zero reduced cost. Any vertex with non-tight diagonal
cannot be an input card. All46hole vertices must lie on a single directed cycle
of tight OFFDIAGONAL edges, hence in one strongly connected component containing
all forced-hole vertices and at least46vertices. No such component gives an
exact geometric exclusion of37for this model; a component is only UNKNOWN,
not an initial circle/key. This test does not decide38..41or larger alphabets.

Budget: deterministic tight graphs/SCCs for2actual framings,2matched controls,
2N255supplied physical plants. For casesD>83+2cap existing dual alreadyexcludes;
D<83+2cap has slack and this zero-reduced-cost SCC argument is inapplicable,
so stopUNKNOWN rather than wrongly deleting non-tight edges. No native solver,
seed search or state-key fitting. Inspect existing assignment cycle decomposition
only as a diagnostic, not a physical cipher witness.

Before actual: two6vertex mathematical matrix fixtures withcap2andlambda2,
optimum10. Positive tight graph has one4cycle plus2selfloops; negative has
two disjoint2cycles plus2selfloops. Brute all6!assignments verifies dual and
optimum; SCCmust retain the first and exclude the second. These are explicitly
matrix/graph mechanics fixtures, not physical source ciphertext or unknown-key
recovery. N255physical26-input plants should not be rejected at37; the procedure
must respect slack. Global affine vertex-renaming repeats both actual graphs;
invariance only, no statistical null/p-value.

Solefull1036data/corpus.json hash6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Bind current independently auditedN255result and dependencies; reuse its frozen
688h0/679h1prefix matrices,348reserve cells unused. Rawzero-based/headerinclusive/
halfopen. All data previously exposed, no blind forecast. Independent checker
verifies dual edges, computes reachability/SCC via transitive closure instead
of producer DFS, checks forced/eligible sets and tiny exhaustive assignments,
and binds corpus/prior/key/code/plan hashes. No assertion of source language.
