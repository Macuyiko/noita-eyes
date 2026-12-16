# N353: insertion/deletion-aware stutter bound

Question: could E1 and W1 be one common ordinary-deck operation sequence with
only four inserted operations (their length difference)? N335's fixed-position
eight-change bound does not answer this: insertion shifts subsequent positions.
This is a different relaxation and explicitly reopens that untested distinction,
not a larger fixed-position budget or a wider panel-pair sweep.

Model: update a shared 83-card deck by fixed position permutation P_input,
then emit the top. Initial decks may differ arbitrarily. Inputs, alphabet size,
permutations, language and plaintext are unknown. Equal consecutive operations
require a constant relative card bijection, including the entering top cards.
An inserted, deleted or substituted operation costs one and may reset that
bijection freely. This last freedom is a necessary relaxation, not a claim
that all resets can be realized by a single shared finite deck key. The bound
counts chosen operations; state-dependent choices need not be plaintext letters.

Use the full sole corpus, but evaluate ONLY E1/W1 raw [0:n) and [1:n), the
latter naming raw1 as entry. E1/W1 lengths 99/103, or 98/102 visible states:
four-operation length difference in both. No same-plaintext assumption is
imposed; zero-cost alignment steps hypothesize equal chosen operations.

Exact graph: a node (i,j) is an entering state after the previous edit. Compute
the maximal isomorphic visible-state prefix L(i,j). For every 0<=k<L(i,j),
match k operations, then advance one/both traces by one edited operation,
cost one, resetting the map. A terminal equal-length suffix within L costs
zero. Reverse-grid dynamic programming finds the minimum relaxed edit count.
Save every L, first conflict and reverse distance; a path gives an upper
witness and all edge potential inequalities certify the lower bound.

Falsifier: minimum >4 excludes four insertions under this model. Minimum4
only retains the explanation, without proving identical text, edit locations,
an 83-card key or historical mechanics. No adaptive extra pairs/shift budget.

Before actual evaluation: enumerate all binary visible traces of lengths1..4,
compare against an independent stepwise edit/match automaton retaining current
partial map. Six fresh 83-card/37-operation full-nine-shape planted fixtures,
four insertions in W1 after the first operation, must have bound exactly4
under both entry framings. Store exact supplied keys/word/alignment hashes.
These test structural alignment recovery, not cipher-key or language recovery.

Budget: complete all grid nodes/edges for four actual/control-framing cases,
six fixtures/two framings, and the 900 tiny pairs. No solver or timeout budget.
One already pinned N242 control gets the identical pair/framing search; it
preserves raw counts, bigrams, repeated-fourgram multiplicities, not the whole
cross-panel alignment structure. It is not a null distribution or significance
test. Global relabels are invariances, not extra negative samples.

Everything is preexposed. This is a descriptive conditional bound, with no
fit/holdout split, plaintext prediction or independent replication claim.
Record corpus/control/keys/code/plan hashes, use canonical raw zero-based,
header-inclusive half-open intervals, and run verify.py before a baseline claim.
