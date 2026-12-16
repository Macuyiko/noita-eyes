# N412. A noncommuting square under common reset

If all symbol shuffles commute and panels start with the same
deck, the relative card-label permutation between two aligned
states belongs to one conjugated commuting group. Equal inputs
preserve that relative permutation along a shared run. A pair
of reads from the same slot gives an entry of its card map.

All 34 cases give the same contradiction. The E1/W1 run supplies
a map F with 56 to 42 and 19 to 13. The E4/W4 run supplies a map
G with 56 to 19 and 42 to 54. Hence G(F(56)) is 54 and F(G(56))
is 13. All four witness pairs use fixed read slots even in the
switched cases. The independent checker verifies both complete
run alignments and the four raw pairs. The fixtures check a
commuting pair and a noncommuting pair.

This excludes commuting physical symbol shuffles under the
shared reset and either seam repair or any of the 32 specified
switch cases. It does not identify a noncommuting key or rule
out independent panel resets. All 1036 cells loaded, raw zero
external, all exposed.
