# Static-token factorization of an interior-insertion deck

Fix an initial deck, insertion position k, and initial center H. Give every
noncenter reserve slot a token labeled by the raw card initially occupying it.
Let B be the tokens initially to the LEFT of k; right tokens are its complement.
Within each bank, order tokens from nearest the center to farthest.

When a noncenter card c is selected, its token b transfers to the old center
card. Removing c and inserting it at k puts that old center at the nearest
position of the selected bank, shifting the intervening cards. At token level,
the operation therefore removes b from its bank and inserts b at the bank's
front. No token changes bank. Other-bank order is unchanged. Selecting the
center itself is identity; record None and leave all ownership/bank state alone.

## Ciphertext -> tokens given H, without initial order

Initially owner(c)=c for c!=H; the current center H has no reserve token.
For each raw output c: if it is the current center, emit None. Otherwise emit
b=owner(c), delete owner(c), assign owner(old_center)=b, and set center=c.
No initial position, insertion depth, bank assignment, plaintext or selector
appears in this calculation. It is unique GIVENH; H has NOTbeen recovered.
For different proposedHthe traces can differ. Every panel resets ownership.

Conversely, fixedH, initial two token-bank orders and this token trace determine
every physical selected slot. A token b at bank distance r gives k-r if left,
k+r if right; Nonegives k. The transfer induction reconstructs the emitted raw
card exactly. The initial deck is left-bank REVERSED, H, right-bank. Thus this
is an exact factorization, not a repeated-card-only relaxation.

## Repeat and first-occurrence formulas

After token b is selected it is first in its bank. If its preceding selection
is at u, each distinct other same-bank token selected in(u:t)enters ahead of b
once; its further selections only reorder tokens already ahead. Other-bank
or Noneevents leave b unaffected. Therefore

    r_t = 1 + |D_t intersect bank(b)|

where D_t is the set of distinct intervening non-Nonetokens. D_t is computable
from ciphertext plusHalone. Write M as a bitmask of left-bank tokens. For a
left token the added count is popcount(D_t&M), for a right token it is
popcount(D_t)-popcount(D_t&M). This eliminates initial-order variables from
every repeated-token position, although bank assignment is still unknown.

For a token's FIRSTselection, let q_b be its initial distance from the center,
and P_t the distinct non-Nonetokens selected earlier. Previously selected
same-bank tokens initially ahead of b were already counted by q_b; those
initially behind b have now moved in front. Hence

    r_t = q_b + #{a in P_t: bank(a)=bank(b), q_a>q_b}.

These equations do NOTrecover bank colors or q. They suggest a future search
over at most82bank-color bits conditional onH, with initial ordering deferred.
The repeated-rank support alone is only a necessary subset of a full key;
survival or a low-diversity cut is not full mechanical compatibility or plaintext.

For Noita-sized keys, physical initial order needs about413.9bits; bank
membership alone needs at most82bits conditional onH. This is a search-variable
factorization, not a compression/identifiability theorem, complexity guarantee,
new evidence for the cipher, recovered historical key, or solution. UnknownH,
first-token positions, selector mapping and meaningful text remain unresolved.
