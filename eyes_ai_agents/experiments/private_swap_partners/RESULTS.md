# N398. One swap per symbol with arbitrary hidden partners

Each symbol reads a slot and its fixed transposition swaps that slot
with a permanently unread slot. A genuine same-symbol switch cannot
work. A transposition moving two read slots must exchange them with
each other, so neither card reaches an unread partner.

The fixed-head repairs also fail, even if every symbol can choose a
different partner and each panel can start from a different deck.
A card stays in the set of heads attached to one partner and that
partner itself. Thus two emissions of the same card in one panel
require the same partner. If a head emits two first appearances,
the earlier emission must be the first use of its partner in that
panel. Only that use can install the partner's initial card into
the head, giving the head its second globally unseen card.

All three policies force E1 raw 41 and 69 to share a fixed head.
These are first body appearances of 44 and 11. Their partner is
also the partner at E2 raw 46 by group equality. E2 raw 46 and 22
both emit card 13, so they use the same partner. E2 raw 22 is in a
group with E1 raw 22. Thus E1 used the partner before raw 41.

Each fixed-head policy has 15 certificate occurrences. They may
overlap. The independent checker verifies the shortest raw
certificate for all three. Planted multi-partner positive and
negative fixtures pass. The result uses all 1036 exposed cells,
with raw zero external to the deck body. It leaves involutions
with multiple swaps or other read semantics open.
