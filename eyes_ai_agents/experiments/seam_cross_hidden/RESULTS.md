# N430. Hidden-slot use by the two seam swaps

For P4 and the retained seam, exactly one of the two gap
updates must touch the hidden slot it does not use for the
mandatory swap. Either side can do so locally. P4_data
requires E5 to touch its other hidden slot and E4 to leave
its other slot fixed. Both cases rule out a uniform update
that always swaps through both hidden slots, or one that
always leaves the unused hidden slot fixed.

The local test conditions on the N428 destination pattern
and two disjoint swaps per gap symbol. All four extra-slot
flag pairs were tested for each policy. All SAT witnesses
were independently replayed with raw maps and flag checks.
No full-deck trajectory or plaintext is recovered. Full
1036 cells loaded, raw0 external, all exposed.
