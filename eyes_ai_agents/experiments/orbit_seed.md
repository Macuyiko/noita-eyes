# N2159. All glibc seeds for two contiguous reflection rings

## Scope

N2158 model. Either common raw 0 or common raw 1 reset, three fixed
input-selected rows reflecting two circles, each a position orbit.
Assume the 60 weak input ties. No language, alphabet cap, specific axes,
structural no-doubles or three-gap-diversity assumption. All data exposed.
Raw zero-based starts E2 45,80 and W1 40,70.

Take a single unsigned 32-bit seed. Use the glibc additive rand recipe
of pair_seed_calendar.c, first 82 draws, descending Fisher-Yates
j = rand() % (i+1) from ascending 0..82. Take either this permutation
or its inverse. Read in any nonzero stride mod 83 from any start.
Cut into two consecutive nonempty pieces of any sizes. Close each
circle with arbitrary origin and orientation. This includes regular
alternating deals as a stride. It excludes general interleavings,
other generation algorithms, preceding draws and independent shuffles.

## Filter

N2158 shows four equal directed distances on C. Before removing the B
arc these distances are either d or d+size(B). Multiplying all positions
by a unit mod 83 preserves the number of distinct distances. Therefore
reject a chart with three or more before expanding strides. Use position
multipliers 1..41 up to reversal (the traversal stride is the modular
inverse). Anchor 64 at zero so B cannot cross zero. If both lengths
occur their difference fixes the B size for that multiplier. Otherwise
try all lengths. Check the B spacing rule and that the required classes
of labels lie together. This C implementation deliberately overadmits
some cuts. A second Python implementation checks each reported case
on the actual two compressed circles. In particular four equal distances
on the master circle need not stay equal after compression.

| chart | seeds with <=2 lengths | preliminary cuts | exact cuts |
| --- | ---: | ---: | ---: |
| forward | 4565919 | 12 | 1 |
| inverse | 4563373 | 7 | 4 |

The only five survivors of the spacing rules are the following.
All six-before labels (16,42,26,67) lie on C in each survivor.

| seed | direction | multiplier | B start | B size | C size | signed spacings |
| --- | --- | ---: | --- | ---: | ---: | --- |
| 339928284 | inverse | 14 | 37 through 40 | 30 | 53 | 3,20,32,1 |
| 2982507700 | forward | 3 | 22 | 17 | 66 | 60,50,63,62 |

## Six moves close the remaining cases

The tied head at offset -6 and the tied head at 0 are each common
to all four passages. For initial C coordinate q and raw start s form
v = (-1)^s (q(card at s) - q(card at s-6)). Switching header convention
only flips all four signs. Two rows agree on C by N2157, so only two
reflection constants act there. Write their difference as t. Six moves
compose to a translation by j t with -3 <= j <= 3. Thus all four v
must lie in one translate of that seven-term progression. Enumerating
all t (even zero), all 64 binary words and all translates leaves none
for either row. The lead positions themselves were not new blind data.

## Reproduction

Compile experiments/orbit_seed.c with Zig cc -O3 -march=native to
$env:TEMP/orbit_seed.exe, then run python -B experiments/orbit_seed.py
--full and python -B experiments/orbit_seed_check.py. The scan covers
256 disjoint chunks of 2^24 seeds. JSON files record hashes and controls.
The native output matched an independent circular-buffer implementation
and direct cuts on 26 relabeled physical keys including signed boundary
seeds. The six-move test recovered the generating difference on 66
synthetic cases across C lengths 11..76. Neither step treats a timeout
as rejection. This excludes the stated seeded construction, not glibc
use elsewhere or all two-ring mechanisms.
