# Conditional reduction, not a construction claim

Let C map fixed physical slot indices to their initial raw card labels. The
panel's displayed first symbol is hypothesized to be h=C[p] for its pivot p.
At every step the current pivot card is the previous output. Choosing r!=p
emits D[r] then swaps D[r] with D[p]. Injectivity of the deck immediately gives
output != previous output. This includes the transition from h to first body.

Maintain R(c)=C[pos_D(c)]. Initially R(c)=c. Suppose the next raw output is c
at slot r. Its normalized carrier is x=C[r]=R(c). The old pivot card head moves
to r and emitted c moves to p. Hence R(head) becomes C[r]=x, R(c) becomes C[p]=h,
and all other entries stay unchanged. This proves the update inductively for
every step, deck size and initial permutation, not only the tiny fixtures.

For a physical slot-letter key H, define F(x)=H(C^-1(x)). The emitted character
is H(r)=F(x). Conversely, for any F and any C, choose H(r)=F(C[r]); it gives the
same decoded text on every panel under this pivot rule. Literal initial order
is therefore redundant in the normalized key. This does NOT identify that order
or extend to initial orders varying per panel under one fixed physical H.

The inverse keeps the card in each initial-card-label slot, initially identity.
Given x!=h, it emits that slot's card then swaps with slot h. Thus all nonrepeat
raw streams given h correspond bijectively to carrier streams avoiding h. Any
such raw stream, including Noita's, is mechanically compatible with some carrier
choices. Re-encoding it alone supplies NO evidence for H/F or the mechanism;
the unknown shared F must predict meaningful plaintext to support a lead.

A raw relabelling pi conjugates R: R'(pi(c))=pi(R(c)), h'=pi(h), x'=pi(x).
This proves global model invariance with F'(pi(x))=F(x). It also proves that
independent per-panel permutations fixing local h preserve all within-panel
raw/carrier repetition patterns and histories. Fixing labels at the pinned
raw ANDcarrier cells additionally preserves their literal contexts. These are
the properties enforced by the joint controls; none implies plaintext equality.

This model selects an absolute physical slot under H and lets the pivot vary
with h. Ordinary fixed-top encryption with a first IV swap, rotated relative
slot indices, extra base shuffles and independently keyed initial decks are
different families. Neither the reduction nor a failed fit covers them.
