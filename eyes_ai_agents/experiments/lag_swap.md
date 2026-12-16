# N2233. The smallest context correction and the cards it moves

Assumptions for the bound are the N2231 fixed injective reads, permutations
selected by previous and current input, all five full alignments (154 ties).
All positions raw zero-based header-inclusive. No numerical meaning of labels.
For the stronger bound also require every emitted card to be outside the
readable slots after its own update, and equal net slot permutations over
W1[30,33) and W1[60,63). Equal products do not require equal inputs.

## Proof

Let P be the update at W1[33] and Q at W1[63]. They are also the updates at
E2[38] and E2[73] respectively. Write P as the correction D followed by Q,
so D = inverse(Q) composed with P. Name slots using the cards in E2 just
before 38. Let d be D in these names.

Use N2231 maps G (W1 to E2 at 33 and 38), F (W1 to E2 at 63 and 73),
S (W1 to W1 at 34 and 64), T (E2 to E2 at 39 and 74). Let S0 be the map
at W1[33] to W1[63] before updating. Interior bigram updates agree, giving
T G = F S and S = S0 inverse(G) d G by following slots. H1 starts at 39
with matching previous inputs because W1[33] and W1[63] are tied.

G(25)=3, S0(25)=23 and F(23)=77. Therefore T(d-inverse(3))=77.
H1 at E2[65] gives T(61)=77. Thus d(61)=3. A one-swap correction must
exchange the slots holding 61 and 3. This already rules out a correction
that never touches the current read slot.

Now impose the guard and equal three-step products. At W1[30] the card
21 is readable. At W1[60] the card 64 emitted at 59 is unreadable. Equal
products preserve that slot mismatch, so S0(21) cannot be 64. Yet S(21)=64
from W1[38] and W1[68]. Hence d must also move G(21)=40 from the H5 pair
at W1[30] and E2[35]. With exactly three moved slots the only choice is
3 to 40 to 61 to 3 in E2 pre-38 card names. These are conditional identities
on exposed data, not predictions on unseen text.

## Attainment

lag_swap.py rebuilds both keys in lag_swap.json from N2232. Same 37 readable
slots, ordinary left rotation and starting deck. All nine bodies from raw 1
through end, all 1027 cells. The matching construction joins the two E2
decks just before the correction by requiring their label map to be T
composed with inverse(d). In the three-cycle case, matching free positions
in the chain ending at 73 induces assignments for the chain ending at 38.
Retain all 30 nonrotation dates. The correction moves slots 79 to 57 to 19
to 79. Both preceding triples consist of ordinary rotations.

For a single swap move the special input previously at W1[28] to W1[32]
and E2[37], allowing a different product. There are now 31 nonrotations.
On input 79 after 6 only, emit as usual, swap slots 6 and 79, then run
the usual 79 permutation. This fires at W1[33] and E2[38]. One special
case suffices but the rest of the table still contains 22 customized
permutations besides rotation. No global simplicity or language claim.

Both constructions are deterministic. Run lag_swap.py to replay, check all
guard conditions and ties, slot products and card names, and 32 generated
nine-panel round trips per key including the override. Hashes in JSON.
No search failure used for exclusion. The compact correction does not
identify a unique cipher or establish the proposed alignment.
