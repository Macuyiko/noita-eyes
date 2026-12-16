# Counting ranks in an interior-insertion deck

Let p_x be the initial position of card x, k the fixed insertion position and
H the initially central card (p_H=k). Active slots exclude k. Every output card
is removed and reinserted at k, displacing the previous output card onto the
side from which the new card was selected. Write s_t for that selected side.
Use distance r=1,2,... from k, and slot i_t=k-r on the left or k+r on the right.

A card selected at time u occupies the center until output u+1, which puts it
at distance1 on side s_(u+1). Until selected again, it stays on that side.
Within either side, each insertion is at distance1, removal preserves the
relative order of all other resident cards. Thus already-emitted resident
cards are ordered by descending time of their most recent emission; unseen
initial resident cards remain behind them in their original relative order.
The center is excluded from both side lists. This is an invariant, not a
plaintext-alignment premise.

## Repeated card at t, last emitted at u<t-1

Its side is s_t=s_(u+1). For every OTHER card x, let v_x be its last emission
before t. Count it ahead of the selected card exactly when

    u < v_x < t-1 and s_(v_x+1)=s_t.

The upper strict inequality excludes the current center. Add1 to this count
to obtain r_t. Earlier unseen cards and the un-emitted H cannot be ahead of
this repeated card. Adjacent identical raw outputs would select k and are
forbidden in this model.

## First raw appearance at t

If selected card c is not H, s_t is the sign of p_c-k. Count:

1. Every previously emitted x with v_x<t-1 on side s_(v_x+1)=s_t;
2. If t>=1 and H is still un-emitted and H!=c, the initial center H on side
   s_0=s_t;
3. Every OTHER still-unseen initial card x on the same side as c whose initial
   distance to k is smaller. Equivalently p_c<p_x<k on the left, or
   k<p_x<p_c on the right. The initial H is excluded by strict inequalities.

Add1 to obtain r_t. If c=H and t>0, s_t=s_0, term3is empty and term2excludes
c itself. This is H's true rank after being inserted by the first selection.
The initial output c_0=H must explicitly be forbidden: H is still at k then.
It is the only extra initial-center case; no guessed header is required.

## Exactness and useful reduction

The invariant proves these formulas for every key and valid output history.
Conversely, initial p a permutation, legal side equalities, these exact ranks
and slots i_t in a fixed S not containing k imply physical replay by induction.
Hence a full witness is sufficient, not just a repeated-card relaxation.

For constraint construction, repeated-card direction equalities can be united
before solving. Initial position comparisons are shared globally. The formulas
then need sums of binary equal-side terms and static initial-order terms,
rather than 83 fresh card positions and their shifts at every cell.

Reflection p->82-p,k->82-k,S->82-S preserves emitted raw cards and reflects
every slot. Restricting k<=41 covers every physical key modulo that symmetry;
it does not fix a raw card label or identify a historical numerical key.
