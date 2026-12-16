# Root labels can constrain a fresh head directly

Model: emit deck[h], swap h with h+D, rotate rightS on n unique cards.
Initial root is arbitrary. At time t remove the common rotation, giving
stationary head x=h-tS and partner x+D. Assume gcd(D,n)=1. Let T be an
individually nonrepeating prior output prefix, with at least one unseen
label. Define seen[q] iff root[q] belongs to T.

There is a unique carrier array satisfying

```
carrier[q] = root[q]       if root[q] is unseen
carrier[q] = carrier[q+D]  otherwise
```

Every fresh next output c at head h satisfies carrier[h-tS]=c.

Proof: every prior active stationary head lies among the root positions
of labels already emitted. Before a label's first emission it either
remained at its root position or moved passively into a previous active
head. Induction therefore proves the active-head assertion. An unseen
card c only moves passively, from x+D to x, and every such x is a root
position of an already emitted label. Its current slot thus follows the
forward +D chain through seen root positions to its original unseen
root label c. That is exactly the carrier recurrence. Because +D forms
one cycle and at least one root label is unseen, every seen run ends at
an unseen anchor. Backward filling from each anchor proves existence
and uniqueness; arbitrary carrier fixed points are not allowed.

This is a necessary basin-membership channel, not a position decoder.
Example n3,D1,S0,root[0,1,2]: after emitting head0 the deck is[1,0,2].
For T={0}, carrier[1]=1, but card1 is actually at position0. A symbolic
candidate head1 for next output1 passes the channel yet fails the deck.

Prefix uniqueness is essential. Same n3,D1,S0 with inputs[0,1,1] emits
[0,0,2]. Just before the fresh2, carrier[1]=1 although actual head1
emits2: emitting old0 again had activated a slot outside the original
seen-root set. Therefore stop at the first ciphertext repetition; local
freshness afterwards does not restart this theorem.

No alphabet-size or contiguous-window bound, plaintext equality, universal
no-double property, language or common state between different panels is
needed for this single-panel statement. Same-rule first nonce is included
if modeled as an ordinary update. Composite n with nonunit D can have an
entirely seen component and unanchored carrier equations; not covered.
D0 requires separate treatment. Fully seen cycles have n constant solutions
even for unit D; do not impose a spurious unique carrier there.

Use as a redundant solver channel: tie seen[q] to root-card membership in
T, impose the anchored carrier equations, and link each allowed head h
to carrier[h-tS]=observedCT[t]. Preserve the full physical model. Before
claiming acceleration, check complete tiny projected keys and run planted
recovery with the same fixed selection/evaluation budget. The finite
checks here establish semantics, not solver acceleration or actual keys.
