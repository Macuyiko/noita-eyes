# Abelian84-position blank-swap input offsets

New construction, not N322's bipartite grid:83 distinct eye tiles plus a
blank occupy a regular abelian group G of order84. Input d!=0 moves the
blank from v to v+d, emitting and exchanging that tile with the blank.
All offsets allowed, no nearest-neighbor/bipartite assumption, alphabet
cap, language or tile-coordinate chart. The initial arbitrary tile layout
is common across panels, with blank at0. Fixed inputs are reversible and
in the blank-relative frame are fixed position permutations, guaranteeing
isomorphism for repeated input words. The full tile state is not abelian.

From ciphertext alone trace symbolic initial-location tokens: initially
blank token0 and tile c at token c+1; emitting c moves blank to that tile's
current token and moves c to the previous blank token. Let q_j be the
unknown coordinate of initial token j (q_0=0, all84 coordinates distinct).
Input at t is q_destination-q_source. Assumed equal inputs give exact
homogeneous integer rows q_b-q_a-q_d+q_c=0. Use three corrected trimmed
long-window hypotheses, and separately add trimmed stutter. Payload offsets
0,1,2 are separate common-reset framings. No Caboose or other alignments.

Falsifier: every abelian group of order84 has a surjective homomorphism
to F7 (also F3 and F2). A bijective q must therefore give exactly84/p
initial tokens at each residue of such a projection. Compute the linear
solution space over p=2,3,7 and its forced-equality token classes. Any class
larger than84/p proves impossibility, with explicit rowspace certificates
for the equality claims. If none is oversized, leave this test unresolved;
no full key or group embedding follows. No enumeration of field assignments
or target optimization in this registered test.

Budget: six cases times three primes, finite83/84-variable elimination and
column-signature grouping. Controls: eight fresh target-length physical
sources, four on Z84 and four on Z42 x Z2, arbitrary initial keys and37
random nonzero code offsets. Input words copied at the four corrected
windows. Same matrix/field procedure; generating projected coordinates
must satisfy every row and each forced class respect residue capacity.
Exact source/input/key hashes recorded. Independent checker reconstructs
blank token edges by inverse-token positions, rebuilds integer equations,
verifies modular row combinations proving each forced equality in any
oversized class, and checks the final cardinality contradiction. Known
physical sources validate the invariant; no unknown-key recovery claim.

The motivation is the exact input-difference representation on84 symbolic
positions, not an automatic odd-wraparound rescue of N322. A surviving
linear test would not justify a whole-family fit. UNKNOWN is not exclusion.
Full data/corpus.json1036 symbols, all previously exposed; payload offsets
explicitly named, raw zero-based/header-inclusive/half-open. No holdout or
predictive inference. Earlier grid and hold-array results remain unchanged.
