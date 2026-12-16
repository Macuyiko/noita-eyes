# Nonrepeating prefixes have disjoint unseen-origin basins

Remove Naugam's common rotation into a clock. Just before raw step t, physical
head h corresponds to stationary slot x=h-t*S modulo n. Each update in this
frame swaps x with F(x)=x+D. F is FIXED across clocks/panels. Start from the
same root. Let T be the union of labels in two observed prior prefixes, U
all other labels; let V be the initial root positions of T labels.

Suppose neither individual prefix repeats a label. Every active stationary
head during either prefix lies in V. Indeed, before a card's first emission,
it either remains at its initial position or moved passively into an earlier
active head. By induction earlier active heads lie in V, as does that card's
initial position (its emitted label belongs to T).

Track a card c in U. It is never active, so it can move only passively, from
F(x) to x with x in V. Hence its possible stationary positions are its own
initial origin r_c and backward predecessors through V. Equivalently, a
candidate position x follows the unique forward F-chain through V to r_c
before hitting a different position outside V or a loop inside V.

These basins are disjoint for different unseen origins: a function's forward
chain has only one first exit from V. Therefore two DISTINCT target labels
outside T cannot occupy the same stationary position in the two decks:

    h_A[t]-t*S != h_B[u]-u*S (mod n).

No compatible ordering of shared labels is required. It is enough that each
prefix is internally nonrepeating, and both target labels are absent from
the UNION. This strengthens the unexecuted merge-schedule lead. It is a
constraint on a particular swap mechanism, not generic GAK/XGAK or plaintext.

Card-label renaming makes the common root identity without moving positions,
so finite identity-root tests can exhaust all labelled prefix patterns at
small n. General n validity rests on the argument above, not small examples.

No alphabet-size bound, contiguous window, universal no-double axiom, equal
input word, or phase equality t=u is needed. If the first visible symbol is
an emitted full-domain nonce using the same update from the common root,
it is just another prefix event and the result still applies.

For arbitrary shared post-shuffle P and partner map f, stationary partners
are P^-t f P^t and may depend on time. A fixed functional graph, and hence
this basin proof, cannot be assumed. PLAN.md's explicit noncommuting f/P
control demonstrates failure. Internal repeats can also put an already emitted
active card outside V; locally fresh but union-old targets are not in U.
The other two controls isolate these essential boundaries.
