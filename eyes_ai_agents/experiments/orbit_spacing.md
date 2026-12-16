# N2158. Initial card geometry from the four returns

Common root at raw 0 or 1, 60 weak input ties, three shared shuffles
each reflecting both circles by x -> axis - x. Position orbits are
the two circles. No guard needed for the spacing test. Coordinates
are raw zero-based. All data previously exposed. No language or crib.

## What the starting deck has to look like

Write q(c) for the initial position of a card on its own circle.
At time s its position has form sign(s) q(c) + b(s), where the sign
alternates with each move. Consider E2 starts 45,80 and W1 starts
40,70 in that order. N2157 puts the cards at offsets 0,2 on the same
circle C, and those at 1,4 on the other circle B. Call the shared read
heads at these four offsets h0,h2,h1,h4. Denote the reflection constant
at offset j by a_j on whichever circle is under consideration.

Transporting the second read back two moves gives

    sign(s) (q(card2) - q(card0)) = h2 - h0 - a1 + a0.

Every term on the right is fixed across all four copies. Thus the
following directed spacings must agree, up to a common sign convention.

    C: 64 -> 6, 41 -> 57, 47 -> 48, 68 -> 17

Similarly, transporting back three moves on B gives

    sign(s) (q(card4) - q(card1)) = h4 + h1 - a1 + a2 - a3.

Only a3 varies. All offset-3 moves agree on C by the repeated card at
2 and 5, and the first and fourth copies must differ on B by N2157.
The third shuffle cannot also agree on C, since a single reflection
cannot generate an orbit of eleven positions. Thus exactly two choices
remain. The following spacings have exactly two values, with the first
and last different.

    B: 49 -> 13, 72 -> 23, 44 -> 19, 46 -> 13

Subtracting the outer two cancels 13. The shorter circular distance
between 46 and 49 equals the shorter distance between the two B-axis
constants that agree on C. For N2157 these constants are 0 and 1.
Here axis means the constant in x -> axis - x, not the geometric
angle of the reflection line. The N2157 deck has spacings 26 four
times on C and 29,29,30,30 on B.

## Finite order test

Allow any partition of one cyclic order of the 83 labels, retaining
the induced cyclic order within each ring. Independent rotations and
reversals are immaterial. N934 supplies all glyph orders (120 direction
permutations, six axis priorities, eight mirrors, lexicographic or
reflected Gray). Also test numeric multiples of each nonzero stride mod
83 up to reversal. Apply only the two spacing rules and orbit membership
from the weak ties. A directed spacing counts same-ring labels in the
half-open cyclic arc. Unlinked labels with equal arc membership can be
counted together without loss. Every positive is expanded and checked.

| family | tested | spacing possible | also C size 42 | min B separation any size |
| --- | ---: | ---: | ---: | ---: |
| glyph | 2880 | 8 | 5 | 3 |
| stride | 41 | 2 | 0 | 12 |

Only strides 15 and 19 survive the relaxed spacing rules. For C size 42
the five glyph survivors require separations in the union 4 through 12.
No tested order fits separation 1 or 2 for any partition or ring sizes.
Twelve random interleavings of the N2157 physical key pass at separation
one. The initial uncompressed distance solver timed out on a subcase.
The grouped version completed all subcases, with no unknowns. These are
necessary conditions, not complete fits. An additional arbitrary shuffle
or reordering inside a ring falls outside this order test.

## Independent full-panel projection

orbit_half.py uses N2157's fixed C heads and arbitrary positions for
the eleven mandatory C cards. Every occurrence of those labels must
read a legal head and use its binary action. Other reads may use either
action subject to prefix consistency and tied moves. N2157 additionally
requires equal offset-6 actions across copies, offset 3 uses the paired
rows and offset 4 the singleton by the guard. Both raw starts admit
a relaxed path through all nine panels. A pinned synthetic check uses
literal deck updates. Larger projections try all 42 positions with
the old membership or with membership free, 90 seconds per case and
eight workers. See the JSON for statuses and branch counts. No timeout
is used as an exclusion.

Run uv.exe run --no-project --with ortools python -B experiments/orbit_spacing.py
and likewise orbit_half.py. The corresponding JSON files include hashes.
