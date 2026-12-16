# N411. Orbit lower bounds with panel-specific starts

A card label in one panel no longer identifies the same initial
slot in another panel. The shared shuffle key still puts all
cards read at the same physical slot into one orbit. Build
components on panel-card pairs and take the largest distinct
card count from any single panel in each component.

The bound is 33 for both fixed-head repairs and 30 of the 32
switch cases. The other two switch cases give 22. Thus the
80-slot result depends strongly on a common reset. In the
repairs, omitting all E4 equalities drops the bound to 11.
Omitting W4 or E5 drops it to 10. The omission runs show
sensitivity to the alignments and are not independent trials.

The independent bipartite traversal verifies all cases and
omissions. These are necessary bounds, not feasible orbit
partitions or a key. All 1036 corpus cells loaded, raw zero
external, all previously exposed.
