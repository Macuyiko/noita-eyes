# The H3 alignment constrains 48 ring distances

Under the shared circular jump model, H3 (the trimmed E4/W4
alignment) bounds the distance between 27 pairs of symbols
directly. Following those bounds through other symbols gives
48 pairwise distances below the trivial 41-slot bound. The direct
bounds are between one and six slots. None overfills a neighborhood
on the ring. H1 and H2 add no bounds in this calculation, and all
seven policy subsets survive.

The reason is that skipping one symbol changes the forward arc
length by one or zero. Equal jumps at two aligned cells therefore
make the change in their paired rank difference, measured two
cells apart, at most one modulo 83. Summing up to three signed
equations gave nine distinct pair bounds, including the previously
known adjacency of 5 and 57. A separate propagation pass followed
the rank differences along the full alignment. The shared symbol
26 immediately before the first retained H3 input anchors that
chain. For example, 19 and 56, 40 and 67, and 74 and 78 each
must lie within two slots.

The full-chain pass was declared after the short-sum results.
It uses the same exposed inputs and constraints. It is a
necessary-condition calculation for the assumed equal-input
alignments. The bounds do not determine where these symbols lie
or establish a complete compatible ring.

The independent checker verified the raw source triples, signed
cancellation counts, explicit certificates and both kinds of graph
paths. The two known rings and the saved H2 witness retained all
bounds relevant to them. All 1,036 cells of each dataset were
loaded. Coordinates are zero-based, header-inclusive and half-open.
All inputs, code, and frozen ring hashes are recorded. No plaintext
was recovered.
