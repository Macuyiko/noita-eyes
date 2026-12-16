# N46 elementary reductions and scope

This explains the frozen protocol, not a post-evaluation change or a claim that
Noita uses these operations. The canonical corpus and previous failures were
already exposed. All resulting exclusions, if verified, are model-conditional.

## Four representatives suffice

Number reserve positions 0..81, separate from physical top position 0 (reserve
coordinate p has physical rank p+1). Let R_s translate reserve coordinates by s
and fix top. A unit u modulo 82 induces a reserve permutation F_u, fixing top,
with F_u R_s = R_(us) F_u. A top swap with reserve coordinate h becomes a top
swap with coordinate uh. Transform the initial deck by the SAME position
permutation. Every emitted raw card and the number of active selectors is
unchanged, for any input stream and every panel reset.

The unit orbits on strides are gcd(s,82)=82,1,2,41, represented by 0,1,2,41.
There are respectively 1,40,40,1 strides. The implementation records a unit
mapping EACH stride to its representative; the checker exhausts all position
images of the base and all 82 top swaps, as well as known-key literal outputs.
This is a group-theoretic reduction, not a scan selecting the best-looking
stride. It assumes an arbitrary unknown common initial deck and arbitrary
nonzero selector locations, not a fixed numerical initial card order.

## Orbit-coverage certificates

Let S be the active reserve positions and let C be the union of their R_s
orbits. C is invariant under rotation. A reserve token initially outside C can
never be selected: rotation keeps it outside C, and swaps only touch top and S.
Thus every card that can ever reach top is either the initial top or starts in
C. With orbit length L, |C| <= |S| L <= 26L. Across all panels sharing the same
reset and active positions, the number of distinct observed labels is at most
1+26L. A prefix with 28 distinct labels refutes stride 0 (L=1); 54 refutes
stride 41 (L=2). The certificates give the source coordinate for each distinct
label and need not identify the initial top. No probabilistic assumption is
used. Shared reset and a shared active dictionary are essential to this global
bound; panel-specific choices are outside scope.

## The class-2 necessary condition

Token ownership transfers from the emitted reserve card to the old top at each
swap, independently of its unknown initial position. With stride 2 its residue
at time t is q_b+2t modulo 82. For each token b, derive ALL its occurrence times
from the raw panel and proposed initial top, compute O_b={2t mod82}, and require
q_b+O_b to lie in a single set U of at most 26 positions. All q_b are distinct.

Multiplication by 2 is not invertible modulo 82: times collapse modulo 41.
Consequently distinct-residue counts and rankings MUST be rebuilt for ALL
tokens before selecting the frozen richest eight. Transforming only the eight
stride-1 rows would be a different, unauthorized subset policy.

The common translation gauge still permits the first selected q to be 0.
The two reserve orbits do not invalidate it: translating all q and U commutes
with R_2, even if the translation exchanges those two orbits. Further possible
symmetries need not be removed for an exact necessary-subset search.

The unchanged N45 solver exhausts injective translations of the selected rows
under a hard 500,000-position-test cap. A complete subset contradiction excludes
that top; a surviving subset proves no full-key compatibility. Any budget
UNKNOWN remains UNKNOWN. Every top must be refuted to exclude class 2, and
every class must be refuted to exclude the fixed-stride family.

## What this family does not contain

The four representatives have uniform reserve cycle types: identity (82 fixed
reserve points), one 82-cycle, two 41-cycles, and 41 two-cycles. Any reserve
permutation with one of these cycle types is ordinarily conjugate to the
corresponding representative. Arbitrary initial deck/selector locations mean
the same exclusions extend to those conjugate bases, if the representative
proofs pass. A moving output position or unequal reserve-cycle lengths is NOT
covered. Neither are larger selector caps, selector 0, extra updates, headers
with a special function, multiple swaps or state-dependent operations.

## Verification and completion boundary

The new producer reuses the unchanged N45 bitset DFS, not an old workspace
framework. The checker independently derives inverse token ownership, clock-2
residues, position-table mechanics and explicit orbit coverage. Every new
claimed UNSAT gets independent ascending transcript/counter and reverse-order
frozenset verification; N45 class-1 proofs are separately hash-bound and replayed.
Fresh known-key subset positives test soundness/admission, not full historical
key recovery. Controls receive the same entire four-class policy and budgets.

These are exact negative-model questions, not a search for readable outputs.
Even a verified complete-family exclusion supplies no historical mechanism,
key, language, meaningful text or independently distinguishing solution.
