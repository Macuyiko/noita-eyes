# Combine packed cycles into 37 partial input maps

Keep every cycle in the first successful packing per case.
Merge the cycles that trace equalities or shared directed
edges require to have the same input. Reconstruct this
partition independently from the archived cycle list.
Two groups that touch a common label cannot share an
input. Color the resulting overlap graph with 37 inputs,
including both controls at this common target size. The
controls originally used 17 and 21 inputs. This test
allows alternative partial books of size 37.

Pin a maximum-degree label's incident groups to distinct
color names, and give each solve 30 seconds in
5,000-conflict slices. If too few colors appear, split
groups from existing colors to populate all 37.
Verify every observation and all 93 ties for each partial
book. Check global unique readout on all defined states.
Then test a necessary parity completion. Every partial
input with an odd number of unused labels needs at least
one additional fixed point. Try assigning one distinct
unused, globally permitted label to each such input via
matching. A pass still leaves the other missing cycles
open. Save the exact maps and all matching assignments.
