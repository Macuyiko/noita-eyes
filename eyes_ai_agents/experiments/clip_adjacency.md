# Five turns cannot explain three equally spaced hidden positions

This test uses only adjacent body pairs, with no plaintext ties. All nine
exposed raw[1,end) bodies use zero-based header-inclusive coordinates.
Repeated directed pairs are counted once. The graph has 83 vertices and
843 directed edges. Eye 26 has 19 distinct successors and 32 distinct
neighbors counting both directions. Eye 60 has eight reciprocal neighbors.

## Why this applies beyond the paperclip

Let r be any common bijection from ciphertext labels to positions on a
circle of length 83. At time i after the body read let the origin be o_i
and the emitted card's position relative to it be p_i. Hence

    r(c_i) = o_i + p_i       (mod 83).

If every p_i lies in a fixed arithmetic progression of three positions
and every change in origin belongs to a set S of at most five values,
then after scaling by the inverse of the progression step,

    r(c_i) - r(c_{i-1}) belongs to D = S + {-2,-1,0,1,2} minus {0}.

Here r and S now denote the rescaled quantities. A progression on the
circle means a, a+b, a+2b modulo 83 for any nonzero b. Scale exists
because 83 is prime. Panel starting phases and progression translations
may differ. The common step and turn set are fixed up to this scaling.
The first header-to-body transition is unused. The choices of turn and
position at each time may depend on the input or the entire history.
Even ignoring whether consecutive differences are mutually consistent
leaves no solution. This applies to N2137's hidden positions 0,1,2.
It does not cover three irregularly spaced positions or a changing ring.

## Complete search

Every smaller set extends to a five-element set. The final implementation
enumerates all 29,034,396 unordered five-element subsets of 0..82 with
itertools.combinations, with no reflection or other quotient. For each
set it first tests that the maximum observed out-degree, in-degree,
union degree and reciprocal degree fit inside D, -D, their union and
their intersection respectively.

For two observed vertices i and j and each choice of neighborhood type
at either end, count the intersection and union of the two sets of
labels. Under a proposed rank separation t, these neighbors must map
injectively into the corresponding sets of rank offsets, translating
the second by t. Both intersection and union sizes must fit. In the C
implementation a lower bound on union size becomes an upper bound on
intersection size since the sizes of the two target sets are known.
The direct edge conditions are also applied. A depth-first search
places the largest-neighborhood vertex at zero by translation and
always assigns a vertex of smallest remaining domain. Each placement
intersects all remaining domains with those allowed by the assigned
separation. Separation zero is excluded, enforcing distinct ranks.

880 cases exceeded the 5000-node cap. All were exhausted on rerun, with
a maximum of 66399 nodes. No positive embedding or unresolved case.
An earlier search using additional lag-two and lag-three restrictions
also found none. The adjacent-only search stands independently of it.

## Reproduction

    uv.exe run --no-project --with ziglang python -m ziglang cc -O3 -march=native -shared experiments/clip_adjacency.c -o "$env:TEMP\clipadjacency.dll"
    uv.exe run --no-project python -B experiments/clip_adjacency.py full
    uv.exe run --no-project python -B experiments/clip_adjacency_rest.py
    uv.exe run --no-project python -B experiments/clip_adjacency_check.py

48 synthetic physical five-turn paperclip keys using the nine message
lengths were accepted with and without pinned ranks. Reflected pinned
ranks passed too. For a further 160 prescribed embeddings on full or
thinned circulants, the C check agreed with direct edge testing in
80 positive and 80 negative cases. These are algorithm controls, not
evidence of a particular generating rule. See clip_adjacency_check.json
for hashes, counts and seed. No independently checked UNSAT certificate.
