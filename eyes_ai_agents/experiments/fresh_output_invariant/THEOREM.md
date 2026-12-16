# Different fresh outputs require different input positions

Let A,B be two decks containing the same distinct card labels. Let T be
the union of card labels already emitted in either panel. Invariant I(T):
at a position containing different labels in A and B, at least one is in T.
Equivalently, two DISTINCT labels outside T cannot occupy the same position
across the two decks. Common initial decks satisfy I(empty).

Both next emitted labels a=A[hA], b=B[hB] are outside T. If hA=hB, I(T)
forces a=b. Hence distinct fresh outputs force hA!=hB.

Set T'=T union{a,b}; both active cards are now marked. Preservation:

- If hA=hB, the same partner f(hA)=f(hB) is selected, so both decks undergo
  the same transposition. I(T') is merely transported between positions.
- If hA!=hB, a swap puts a marked card at each partner position. A potential
  new collision between two unmarked cards could therefore arise only at
  an active head. Before A's swap, B[hA] is either a or an old marked card
  by I(T), so it is in T'. If B also changes that position as its partner,
  it places marked b there. Thus the other deck has a marked card opposite
  A's new active-slot value. The symmetric argument applies at hB. Overlaps
  and self-swaps cause no exception.

Finally both decks undergo the SAME position permutation P, which preserves
I(T'). Induction permits all raw aligned steps for which BOTH emitted labels
are fresh in the combined prior history. A common new output counts once
and does not imply equal heads. The first repeated output ends this proof's
guaranteed scope; later fresh labels cannot simply restart it.

This applies to all deterministic partner maps f and all shared fixed P,
including Naugam swap-offset plus rotation. It uses NO universal no-double
axiom, alphabet-size cap, contiguous read window or equal-input-word premise.
It also permits full-domain first nonce reads using the same operation from
a common root. It is not a theorem about general GAK/XGAK updates or freely
different initial decks/post-shuffles.

Boundary counterexample: n9,D8,S2,R={0,2,6}, identity root. Two words
[6,0,0,2] and[2,0,2,2] emit[6,7,6,4] and[2,7,6,5]. There are no adjacent CT
doubles and R is universally no-double. After the REUSE of6 at raw2, fresh
labels4 and5 can be emitted at the same raw3 head2. Thus extending the bound
past the freshness frontier would be wrong even within the narrower model.
