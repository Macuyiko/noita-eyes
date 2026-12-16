# One assumed equality constrains five symbols on the ring

If H3's first retained input equality is correct under the shared
circular jump model, labels **5 and 57 must be immediate neighbors**.
The evidence is the pair of ciphertext triples
E4[67:70) = (26, 79, 57) and W4[70:73) = (26, 63, 5).
They start their jumps at 26, omit 79 or 63 respectively, and
must use the same jump.

In a common ring, omission changes the forward distance by at
most one. The two different endpoints must consequently be one
slot apart. Starting at 26 and listing only the five named symbols,
their order must be (26, 79, 5, 57, 63) or its reverse. This order,
with the adjacency of 5 and 57, is also sufficient for that one
input equality. Of all circular orders on the 83 labels, exactly
1/246 satisfy it. That is a count of rings conditioned on this
model and equality, without a statistical claim about the corpus.

All seven nonempty subsets of the three entry-framed hypotheses
survived the necessary checks. H3 is the only source of an adjacency
requirement. Signed cycles of equal-input arcs yielded no additional
nonzero jump restrictions. Zero jumps are forced exactly by returns
to the older symbol. The two planted sources and the existing H2
witness retained their relevant constraints. No solver was run and
the jointly compatible ring and plaintext are still unresolved.

The producer checked 18,336 five-label cases and all 21 full
dataset/policy combinations. The separate audit rebuilt observed
input classes and adjacency causes, and verified the five-label
order count. All data were exposed. The full 1,036 cells, original
source rings, and scripts are hash recorded. Coordinates are raw,
zero-based, header-inclusive, and half-open.
