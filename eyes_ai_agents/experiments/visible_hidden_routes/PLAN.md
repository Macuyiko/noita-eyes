# Hidden slots selected by visible output context

Each read emits the card at a fixed readable slot, then swaps
that slot with a hidden slot chosen by a public lookup of
previous/current eye digits and optional clock parity. Raw 0
is external, previous eye at first body read is a sentinel.
The same physical heads and reset apply to all panels.

Between consecutive emissions of one card, some intermediate
read must use the hidden slot chosen at its earlier emission.
For each of the 128 projections, close all forced equalities
from these disjunctions, joining when the alternatives are in
one component. This bounds how many hidden destinations any
lookup on that projection can use. Test the most separated
lookup after closure for all return clauses. If it passes,
match distinct initial hub labels that never emit before their
first use, and independently replay the entire key. A failure
of the most separated lookup does not exclude further merges.

Exact forced closure only; no speculative merge search. Planted
positive with two routes and a missing-release negative. Full
1036 exposed cells, no plaintext hypotheses or prediction split.
