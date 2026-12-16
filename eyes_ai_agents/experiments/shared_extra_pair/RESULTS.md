# N422. One shared extra pair is too small

Consider a fixed-head shuffle that swaps the read slot with
one hidden slot H. It can also permute a fixed set S of other
slots, disjoint from H and from the read slot for that update.
The extra permutation may depend on the symbol. Outside S,
a read slot can emit two globally unseen cards only if it
was the first slot read, which receives the initial H card.
Thus a group with two first appearances after the opening
read forces its head into S.

Fourteen groups meet that condition in both seam repairs and
the smaller N420 repair. In E3 alone, these groups emit
14 first appearances. The only initially unseen cards that can
first be emitted from S are its own initial cards and possibly
the initial H card. Once emitted, a card can move back into
S but no longer counts as unseen. Therefore S must contain at
least 13 physical slots, regardless of starting decks or
how the extra permutations are selected.

This rules out one shared optional extra pair, including the
deterministic rule that applies it whenever disjoint. It leaves
per-symbol pairs with a large union of support open. Independent
raw audit and planted optional-swap fixture pass. All 1036
cells loaded, raw0 external, all exposed.
