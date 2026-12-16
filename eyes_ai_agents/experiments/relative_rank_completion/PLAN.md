# Exact partial-chart completion for step-ratio feedback

Use the two existing N1145 arbitrary-chart controls with the supplied source
characters in raw [4:n) of panels 1–7. Fit only those panels. The full Eyes
corpus defines the shape. Neither the source nor a partial Eyes chart is known,
so this is a capability diagnostic and does not fit Eyes candidates.

Fix affine anchors and supply true ranks of a seeded nested sample of other
labels. At each node, fully assigned triples define a partial meaning table.
For each remaining label, try every free rank independently and reject it when
newly closed triples disagree with a table entry or with each other. Select
the label with fewest remaining candidates, then most newly closed distinct
triples, then lowest label. Visit ranks in increasing order. Compare this to
the unconditional free-rank domain at the root.

Run three seed orders per control at 24, 32, 40 and 48 supplied ranks including
the anchors. Cap each search at 20,000 visited nodes. Stop at the second solution
or when the tree is exhausted. Claim uniqueness only from exhaustion and test it
against the independently replayed true chart; incomplete searches are UNKNOWN.
Evaluate frozen table accuracy on W4/E5 only on codes observed in training and
report its separate reserve coverage. Both controls and all panels were already
examined, but reserve cells are never used to choose a rank. Use an independent
literal oracle on small residual charts and root domains.

For each tested anchor set, also permute its supplied non-anchor ranks with
four seeded permutations. Evaluate only the root of each decoy, including
direct conflicts and empty domains. This checks pruning against incorrect
partial keys with the same set of labels and available ranks.
