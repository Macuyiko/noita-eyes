# N394. Two shared post-emission destinations

For each frozen case, connect post-emission slot components when
two different cards in one deck state must occupy those components.
Each edge requires opposite destinations in a two-slot pool.
A forced equality with an active read head is also a contradiction.

All 32 full139 switch cases have bipartite graphs and no forced
overlap with a read head. Four graphs have two edges and 28 have
three. P4 has zero edges and P4_data has two, with both bipartite
and no forced overlap. Every full139 switch and P4_data therefore
needs at least two destinations in this relaxation. The independent
checker reconstructs every edge and checks parity by identifying
vertices connected by length-two paths.

A coloring here does not assign physical destinations. Identifying
all components of one color creates new slot equalities and can
force further transport or collisions. This test leaves that
feedback unresolved. It uses arbitrary fixed permutations and
starting decks and assumes a shared destination pool separate from
the read heads. The corpus is fully exposed, with raw zero external
to the deck body.
