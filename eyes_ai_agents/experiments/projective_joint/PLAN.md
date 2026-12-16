# Joint projective embedding

Exact finite search for each frozen Caboose alignment independently.
Use all 1036 corpus cells to recover the frozen raw-coordinate maps.
Require distinct coordinates for all observed labels and one
fractional-linear permutation per map. Unused labels can fill unused
coordinates. Normalize the labels 70,61,77 to infinity,0,1, since
they form a directed path in the first map and PGL acts sharply
transitively on ordered distinct triples. Enumerate 82 choices for
the first generator and all 571704 for the second. The component
of those three labels under the first two maps contains both ends
of three distinct edges of the third. Those force the third
generator uniquely. Propagate through all components, enumerating
each unassigned component root and checking injectivity and edges.

One full witness suffices for compatibility. Exhausted enumeration
without a witness excludes this shared projective representation
under the given alignment. Budget is one enumeration per alignment
and control, with a ten-minute runtime cap for observed cases.
Test recovery with three actual projective generators on a relabeled
84-point action, retaining the observed map sizes and fixed
anchor/core requirements. Independently replay any witnesses.
Entire dataset previously exposed. No holdout, plaintext, or
universal deck-cipher claim. The two E4/E5 overlaps are already
excluded jointly and are outside this enumeration.
