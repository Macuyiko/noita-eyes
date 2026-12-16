# Exact relative-order/shared-phase parameterization

Let q map N distinct raw labels bijectively to output positions0..N-1. Fix a raw
anchor a. Define h=q(a), r(c)=(q(c)-h)modN. Then r is a permutation, r(a)=0, and
q(c)=(r(c)+h)modN. Conversely any such r and h define exactly one q. Thus this
parameterization neither removes nor adds output orders: (N-1)!*N=N!.

For an ordinary nonfirst emission, both output positions include h, so their
positive movement modulo N depends only on r(current)-r(previous). At a reset
the previous physical output position is fixed0, so the first movement depends
on r(first)+h. Under the supplied input ring all true moves are<=66<N83, which
uniquely selects each positive modular movement; a residue0 would require83
steps and is forbidden in this particular ring.

At an input destination p let G[p] be the backward distance to the preceding
occurrence of the same character. A forward move d<=L reaches that next
occurrence exactly when d<=G[p]. If d>G[p], it passes an earlier occurrence;
if d<=G[p], none lies strictly inside its traversed arc. Together with the input
position recurrence this is an exact physical encoder model, not a relaxed
language assignment.

The common h is a physical output-wheel phase, not an input-ring rotation gauge
when the supplied input ring and reset stay fixed. A stationary transition
score is invariant under output rotation and cannot identify h. The estimator's
physical prefix selection supplies only a candidate phase; the native model may
replace it and every other hinted value. AddHint contributes no constraints.

These are conditional mathematical statements. They do not identify the input
ring, reset, output alphabet or stationary character law as Noita facts.
