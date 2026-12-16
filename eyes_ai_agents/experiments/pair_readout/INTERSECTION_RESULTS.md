# Shared-card formulation and a supplied-relation diagnostic

The stronger pair-readout formulation did not recover its first fresh
planted embedding within60 seconds (UNKNOWN after60.13 native seconds).
The other two plants and both actual Eyes fits were unrun, as planned.
The13-card pair-readout model remains unresolved; this is no exclusion.
The earlier failed10-second gates are preserved unchanged.

The new formulation keeps the endpoint labeling, canonical vertex names
and explicit13-point relative permutations. It adds a Boolean relation
for two eye labels sharing a card. All partial maps must preserve that
relation, so their induced pair equivalences are compressed. Every included
eye has22 shared-card neighbors, every auxiliary eye zero. These constraints
are redundant with the full78-edge endpoint representation: they do not
change the proposed mechanism or its allowed labelings.

Twelve tiny decisions agree with the exhaustive endpoint-labeling oracle.
The standard-library audit regenerates the fresh plant and checks its
known embeddings, shared-card relations, all map-induced pair equalities,
exact degrees and hashes. The known generating embedding satisfies those
conditions, but it was not supplied to the fitter. No target fits or
learned target relationships are reported.

## A known shared-card graph can be inverted directly

A separate diagnostic supplies the full true relation deliberately. It
does not learn it. For an n-card unordered-pair readout, choose two eye
labels representing intersecting pairs {u,v} and {u,w}. Their common
neighbors are the n-3 other edges incident to u and the single edge {v,w}.
The former form a clique and the latter is isolated within that common
neighborhood. For n>=5 these are distinguishable. Adding the chosen two
eyes to the clique recovers the complete n-1-eye star of u.

Collecting all such stars recovers the n hidden card identities. Every eye
belongs to exactly two stars, hence its card pair is recovered up to one
global renaming. A bipartite matching recovers an inducing vertex permutation
for each compatible partial map. All returned actions are literally replayed.

The direct reconstruction succeeds on27 fresh shuffled complete-pair graphs
(three per n5..13) and on the failed full-size plant when its true relation
is supplied. The recovered stars are checked against the exact true incident
sets, and every recovered edge is checked under the one global vertex
renaming. graph.json stores full fixtures, recovered representations and
source hashes. This establishes a conditional inversion method, not a
successful blind recovery gate or a controlled runtime comparison.

The next concrete obstacle for this route is learning a suitable shared-card
relation from the sparse partial maps. Supplying that relation is privileged
information and cannot admit a target run under the failed gate. Another
unchanged endpoint-search timeout would not resolve this obstacle.

Commands: intersection.py (uv ortools), intersection_audit.py and graph.py
(standard-library uv Python). Receipts retain exact input, plan and code
hashes. All1036 target symbols are loaded from the sole corpus, previously
exposed. Zero target fits, no plaintext, no language or mechanism claim.
Raw coordinates remain zero-based, header-inclusive, half-open intervals.
