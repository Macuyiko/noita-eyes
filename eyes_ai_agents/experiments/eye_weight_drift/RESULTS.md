# Emitted-eye-selected rotations

All three equality policies exclude a common reset for any rotation
distance chosen by the emitted eye and pre-read 27 phase, even with
additional shuffles of already emitted cards. The exclusion reduces
to two equalities and also applies if the rotation distance depends
on the symbol or time, provided both reads of 81 below use the same
rotation distance.

At E3 raw 30 and W3 raw 29, the same assumed symbol in phase zero
emits 81. This is the first 81 in each body. Its initial slot is
shared, so equality of the read slot forces equal accumulated
rotations at these points. Both updates now apply the same
rotation. At the next two reads, the assumed symbols and phases
again agree. The first appearances of 22 and 42 would consequently
have to start from the same slot. This is impossible.

The six common-reset reductions independently replay as the same
two-row linear certificate. More generally the same proof applies
when the accumulated common moves belong to a permutation group
whose element is determined by its effect on the reset slot of 81.
It does not exclude arbitrary permutations that agree on 81 while
moving other cards differently. Nor does it establish the assumed
plaintext equalities.

Under separate resets, none of the six reductions forces a single
pair of cards to share a reset slot. They do not test simultaneous
distinctness or give a physical key. All 1036 cells were exposed,
raw 0 external, with zero-based header-inclusive coordinates.
Input and program hashes are in result.json.
