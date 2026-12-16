# Concrete parity-coupled construction (not an Eyes key)

Nine distinct cards occupy positions0..8; position0is an unread pivot. A fixed
chart labels all81ordered identity pairs, including9diagonals, plus2auxiliaries.
There are83output labels. No chart or initial deck is identified for the Eyes.

The parity of the deck is derived from its permutation; it adds no independent
state or key bit. Track it by toggling after an odd shuffle. To read positions
i,j, output their two card identities in that order when the deck is even and
in reverse order when odd. Label that ordered pair through the fixed chart.

Normal input selects ordered distinct i,j from1..8 (56choices):

```python
output = label[(deck[i], deck[j]) if even(deck) else (deck[j], deck[i])]
deck[0], deck[i], deck[j] = deck[i], deck[j], deck[0]
deck[1], deck[2] = deck[2], deck[1]
```

The three-cycle is even and the final swap odd, so deck parity toggles. One
emitted card enters the excluded pivot; its pair cannot be emitted again by
the next normal input. The fixed final swap leaves that pivot alone.

A diagonal input selects i from1..8 (8choices):

```python
output = label[(deck[i], deck[i])]
deck[0], deck[i] = deck[i], deck[0]
deck[1], deck[2] = deck[2], deck[1]
```

Both swaps together are even. The emitted card enters pivot, so the next
diagonal input cannot repeat that diagonal output. Two auxiliary inputs emit
their own labels and do nothing. Repeated auxiliary input CAN repeat output;
universal no-doubles is not claimed. Total input alphabet66, not established
as the Eyes' alphabet, and no mapping from these commands to letters is known.

For decryption with a known deck/chart, invert the output label. If it is an
off-diagonal pair, undo reversal when the deck is odd and locate the two cards:
their positions uniquely give i,j. A diagonal uniquely gives i. A selected card
at pivot is illegal. Undo the fixed final swap then undo the three-cycle or
pivot swap to recover the previous state. Auxiliaries invert directly.

If two initial decks differ by card relabeling p, their parities differ by
sign(p). Every common input keeps the decks related by p. Hence all their
normal outputs differ by the single map
`(a,b)->(p(a),p(b))` for even p and `(a,b)->(p(b),p(a))` for odd p; diagonals
follow the same rule and auxiliaries stay fixed. This proves perfect
isomorphism under identical input words. It does not prove that arbitrary
observed isomorphs have identical inputs.

This rule can generate the full S9state group: write diagonal permutations as
h_i=(0 i)T with T=(1 2), up to composition convention. Products h_i*h_j^-1
give pivot three-cycles, which generate A9. A normal update is odd, extending
that group to S9. Thus the sign coupling can genuinely occur in this simple
recipe; it is not permanently inactive as it would be under all-even updates.

The experiment fits ONLY a necessary68-label relative-action chart. It does
not fit this physical update rule, all83output labels, common initial deck,
complete decoded inputs or any plaintext. The prototype establishes that the
different action has a concrete reversible implementation, not that Noita
uses it. See PLAN.md, result.json and the independent audit for exact scope.
