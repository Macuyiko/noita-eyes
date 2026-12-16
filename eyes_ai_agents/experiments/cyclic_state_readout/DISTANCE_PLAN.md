# Exact distance and saturation certificates

Build a graph joining eyes that occur in one hypothesized
equal-input output set. For H consecutive offsets on a
prime cyclic wheel, each graph edge moves by at most H-1
positions after normalizing the common progression step.
A radius-r graph ball therefore occupies at most
min(83,2r(H-1)+1) positions. Compute the strongest lower
bound over all centers and all finite distances.

For arbitrary four offsets, any eye with 12 distinct
neighbors exhausts the twelve ordered nonzero differences.
Each difference must occur only once. Two distinct
four-output sets sharing a pair would then have to be
the same translate, a contradiction. Check all gap
pairs and both entry conventions, with no solver or
fit. Audit each distance witness by independent bitset
reachability and the four-offset witness from raw sets.
The saved cyclic plants must satisfy both bounds.
