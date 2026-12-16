# N67 — a global opposite-set obstruction

Everything here is conditional on the fixed-wheel, common arbitrary phase,
contiguous-window model. There is no plaintext-identity or language assumption.

## Source graph and circle geometry

Join two distinct raw labels when they occur in the same original prefix column
of any panels. This graph is G. Under the hypothesis

```text
(q(raw_m[t])+K[t]) mod83 in [0:30),
```

any such pair lies in a common cyclic interval of 30 positions. Its cyclic
distance is therefore at most 29. Let H be the complement of G, without self
edges. H includes all pairs that are necessarily far apart, plus possibly many
unobserved near pairs. An H edge does not establish an actual wheel distance.

Translate q so that q(raw0)=0 and adjust K by the opposite translation. This
does not change any output rank or window membership. Since q is a bijection,
exactly twelve labels occupy positions 0 through 11, and exactly thirteen occupy
positions 41 through 53. The first group contains raw0. Every cross difference
is between 30 and 53 inclusive, hence has cyclic distance at least 30. No cross
pair can be in G, so all cross pairs must be in H.

Thus every true model has a root-pinned complete bipartite H subgraph with sides
of sizes 12 and 13. Within-side edges are unrestricted. This is not a clique
test, not a choice of an empirically favorable root, and not a collection of
independently compatible local matchings spliced into one wheel.

For general n,L, choose a positions 0..a-1 and positions a+L-1..n-L on the
other side. The latter has b=n-2L-a+2 positions. Hence a+b=n-2L+2. The small
fixtures use this same geometry; their dimensions are not substituted for83/30.

All n labels matter, including labels not observed in a training prefix. They
still occupy wheel positions and may belong to the necessary groups. Dropping
them would create an unsound stronger test. Every canonical cell is loaded;
the graph uses the declared 688-cell prefix only, not a replacement corpus.

## Safe coupled pruning

At a search node the selected A already contains raw0, r additional A vertices
are needed from C, and D is the set of labels adjacent in H to all selected A.
A solution extends by r vertices from C and at least b vertices from D.

Any candidate A vertex with fewer than b neighbors in D cannot occur in a
solution. After removing those vertices, a B vertex with fewer than r neighbors
in the remaining C cannot occur either. Repeating those two rules is safe:
by induction no member of any real extension is removed. If fewer than r A
candidates or b B candidates remain, that state has no completion. This is a
bipartite-core capacity argument, not a heuristic cost or a language prior.

Otherwise branch on the smallest selected remaining A value, trying every
possible value in increasing numeric order. Its child keeps only later A
candidates and intersects D with that vertex's H neighborhood. Every sorted
r-subset has exactly one such first vertex, so the branching is complete.
At r=0 any first b members of D form a valid witness; self edges being absent
ensures disjointness from A. No within-side adjacency requirement is imposed.

The node cap is checked before entering a new state. If an unexplored required
state would exceed it, UNKNOWN propagates upward, even if other branches were
proved impossible. UNSAT is allowed only when all required branches finish.
Completing a proof exactly at the cap is not the same as hitting an unexplored
branch beyond the cap. The 0/1/7/8 fixtures distinguish those situations.

## Evidence and quantifier boundary

The producer uses integer bitsets; the independent checker uses literal sets
and reconstructs every graph edge directly from original panel/position pairs.
Both replay the full fixed search, including reductions, branches, counts and
state/outcome transcript hash. An UNSAT result is therefore backed by a complete
independent finite replay, not an unverified native solver status. The digest
alone is not a standalone proof; replay from the bound inputs is essential.

UNSAT excludes the registered clock family because every member would supply
this hole. SAT proves only that the graph passes this necessary condition. The
returned two sets do not determine a bijection, phase table, plaintext ranks,
letters or meaningful text. UNKNOWN proves neither compatibility nor exclusion.
None of these statuses identifies the actual Noita mechanism or solves the goal.

Per-panel phases/orderings, changed header/time policies, noncontiguous support
and larger windows are outside this unchanged model. Previous experiment
UNKNOWNs and failed recovery gates are preserved, not relabelled by this test.
