# A fixed read head cannot emit five different first appearances

Under automatic no-double, each ordinary symbol must swap its
read slot with a slot that is not any ordinary head. Otherwise
the emitted card would still be available on the next read.
Only nonterminal moves matter. A previously unseen card can
follow such an edge only toward the ordinary head. Traversing
the reverse direction would require emitting the card first.

Trace backwards from any ordinary head. It has one ordinary
predecessor, its swap partner, which is not itself an ordinary
head. This gives two starting-slot candidates. A single
exceptional transposition can add one further endpoint and,
if it is an ordinary head, its one partner. There can be no
more than four starting slots. This holds regardless of when
the exceptional symbol is selected or how its read slot
switches. The physical toy fixture attains all four. A finite
independent graph control reproduces the bound.

Under full139 and both P4 repairs, the following first
appearances are required at the same ordinary head.

| Raw position | Emitted eye |
| --- | --- |
| E1 40 | 47 |
| E1 68 | 71 |
| E2 45 | 6 |
| E2 80 | 41 |
| E3 101 | 36 |

W1 raw 40 is also in the group and repeats the first-appearance
label 47 across panels. The group stays fixed in every frozen
cover. With one shared starting deck, the five different labels
require five different starting slots. The contradiction excludes
the remaining single-symbol clock branches from N468, even with
arbitrary switch endpoints and an arbitrary gate.

More generally, k exceptional transposition edges can add at
most 2k origins to an ordinary head. Thus at least two such
edges are needed to explain this group within the stated
architecture. That is only a lower bound.

The result assumes automatic no-double, which is stronger than
the observed absence of repeats. It also assumes a shared reset,
distinct active read heads and the stated equality policy. All
1036 exposed cells, raw 0 external, zero-based coordinates.
Independent first-hit and group audit passed. No key or prediction.
Hashes are in result.json.
