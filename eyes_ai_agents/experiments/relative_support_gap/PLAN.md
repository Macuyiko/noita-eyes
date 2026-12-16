# Shuffle support across alignment gaps

Use fixed-head P4, P4_data and the N420 retained seam. Group
maximal equal-input runs by panel pair and offset. Compare
each pair of runs in a track. Equal updates preserve the
relative card map. Between two runs, each unforced aligned
step can change the map by at most seven slots if both symbol
updates are two disjoint swaps with a shared hidden slot.
For one swap this limit is three. Count the forced changed
sources from both forward and inverse partial-map conflicts.
Compare with the gap budget and verify raw witnesses.
All 1036 cells exposed, raw0 external, arbitrary starts.
Finite scan, no key fit or statistical claim.
