# When the triples cannot be the complete state

Forward-only equality propagation yields no nontrivial ties in
the four N577 windows. The identical symbols in the E1/W1
stutter follow the four mismatches, so this is a convergence test.

Suppose the update of the group number depends only on the group
and plaintext symbol, and the full update for each symbol is a
permutation of all 84 states. Since all groups have three states,
a permutation must send each group onto a different group. The
group update can therefore be run backward given the plaintext
symbol. Under equal plaintext in E1[33:50) and W1[33:50), the
first equal eye, at raw position 37, forces the groups to agree
at the four earlier positions. In particular, 40 must share a
group with 25, and 51, 26 and 20 must share a group.

If the E4[57:90) to E5[58:91) alignment also acts by a single
permutation of the groups, it sends 40 to 21 and 25 to 26.
This puts 21 in the group with 51, 26 and 20, exceeding triple
capacity. Full closure for those two windows reaches six labels.
Without the group-transport premise, even all four windows
force groups of size at most three by this implication test.

In the stronger symmetry construction, where each relative
group permutation commutes with every plaintext-driven group
update globally, each panel belongs to the same orbit of the
updates. All nine panels visit eye 66 at raw position 1, and the
updates are invertible. Distinct resets therefore do not create
separate group orbits for the observed panel states. A commuting
permutation that fixes one group fixes its entire orbit. The
stutter must then act as identity throughout the observed orbit,
which yields the same capacity contradiction. This argument
applies to arbitrary group geometry.

Both closure implementations agree for every subset. Reversible
synthetic group and hidden-slot walks check the distinction.
The full 1036 cells were loaded and all windows are pre-exposed.
No plaintext or key was fitted. See autonomous.json for hashes
and inference traces.
