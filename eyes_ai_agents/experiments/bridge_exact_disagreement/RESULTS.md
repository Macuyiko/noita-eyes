# N442. Exact boundary disagreement

For the W4/E5 bridge, 15 source cards are forced to change
by direct or inverse conflicts. There are also 41 sources
unassigned in both maps but only 39 targets unused in both.
At most 39 of those sources can keep the same target.
Therefore at least 17 sources change. Explicit full
bijections attain the bound without imposing physical
shuffle constraints. The other two panel pairs have exact
minima of three and six changes.

The seven W4/E5 updates can touch at most nine slots through
their mandatory read-to-hidden swaps. The exact boundary
bound therefore requires at least four extra swap occurrences,
strengthening N441's three. The calculation allows arbitrary
starting decks. It neither chooses the swaps nor guarantees
a physical sequence achieving the minimum. The checker
verifies raw maps and full completions. Exhaustive tiny
oracles validate the formula. All 1036 cells loaded, raw0
external, fully exposed.
