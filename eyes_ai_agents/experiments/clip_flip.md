# N2148. From flips to arbitrary affine shuffles

All data exposed. The alignment is E5 raw [33,99) against W4 [34,67)
followed by [68,101), zero based. The 60 other equalities are the
repeat-supported policy in fresh_inputs.py. No assumption about alphabet
size, language or a numerical ordering of ciphertext symbols.

Use one unknown bijection r from labels to slots modulo 83. A deck reads
a fixed head per input and updates by a fixed slot permutation per input.
States and updates in this check are affine maps x -> s*x+b with s nonzero.
A rotation or reflection restricts s to +1 or -1. In either family, two
copies reading the same sequence are related by a fixed affine map
throughout that sequence. Initial phases, orientations and maps between
runs remain free. Hiding the preceding card is outside this argument.

For a run starting with output pair (x,y), every pair (a,b) in it requires
r(b)-r(y) = s*(r(a)-r(x)). This is linear for each fixed s. Reduce over
the field modulo 83 and reject only forced equalities between distinct
cards. Rows sum to zero, so a rank expressed in one free variable must
equal that variable. Sign choices branch independently for all runs.

## Rotations and flips

clip_flip4.py tries all 720720 sets of four omitted West positions.
Remaining runs split at omissions and at the insertion. Test them with
the contiguous weak ties first. For survivors also close the input
equalities transitively and add implied runs, independently branching
over signs. None passes. Fewer omissions are covered by superset inclusion.
A separate three-omission scan agrees. West alone at two omissions has
11 linear candidates. N2146 gives a physical example with two. The
five-difference lower bound with the weak ties is not an attainability claim.

## Wider affine maps

For intact West halves, clip_slope.py enumerates 82 squared slope pairs.
Only 28 survive linear forced collisions. Each admits a placement of all
labels involved. The 37-label largest component has one placement up to
normalizing r(5)=0 and r(6)=1. Each of the 14 other tree components gives
one free rank. In detail the 69 West labels give 53 independent rows,
and the two affine maps' offsets are fixed by the large component once
normalized. Every other component can independently choose its root,
so the remaining two dimensions on the largest component are exhausted
by global scale and translation. The 15 components have sizes 37 and fourteen groups of two or three.

clip_pack.py assigns every remaining component from its root and tests
disjointness. With transitive closure of all ties there are nine additional
distinct-pair triples to check. Singles are automatic, and two distinct
pairs with distinct images determine an invertible map. All 27 surviving
layouts have been checked directly on every run. Only (11,19) fails
placement with these added constraints. The slope ratio after/before gives
23 possible insertion multipliers in the slot-to-label convention.
The (71,71) case corresponds to inverse slope 76 in N2029.

These placements are necessary geometric fits only. No globally consistent
input update table or evolving deck is inferred. No tests were blind.
Controls include 12 generated rotation/reflection decks with four allowed
omissions checked through the search, and 12 general affine decks whose
true slopes were checked against the linear filter.

Run with Python -B in experiments in order: clip_flip3.py, clip_flip4.py,
clip_layout_check.py. The last records hashes, plant key hashes and all
rank assignments in clip_layout_check.json.

