# Nonaffine R3 warm-up search and exact reachable deck groups

**No warm-up using up to three trigger applications fits the Eyes**
for the seven tested rules and any read width through 42. Ordinary
rotations can occur any number of times between triggers. The test
uses all 83 normal strides, both first-symbol framings, and no
structural no-double premise. E1 alone rejects every recipe.

The trigger recipes are the N1048/N1050 swap, prefix-reversal,
tail-reversal, faro, Mongean and inversion formulas, extended
to all strides. Every nonzero stride generates all cyclic cuts.
A warm-up with three triggers therefore has four intervening
cuts, including the cut before the first trigger and after the
last. Fixing the first read head determines the last cut, so
heads outside the width need not be tried. Stride zero has
only identity cuts.

| Trigger applications | Tested recipes per framing, after first-head screening | Longest E1 prefix, raw 0 emitted | Longest E1 prefix, raw 0 external |
|---:|---:|---:|---:|
| 0 | 24,115 | 16 | 15 |
| 1 | 2,000,971 | 19 | 18 |
| 2 | 166,080,019 | 25 | 25 |
| 3 | 13,784,641,003 | 34 | 33 |

The counts are recipes and can include identical decks. The two
full-grid controls each use two triggers in the warm-up and recover
the exact rule and physical deck uniquely on the seven training
panels. The third control uses three triggers and recovers the
exact physical deck with the rule supplied. Independent enumeration
confirms that the third deck cannot be obtained with fewer than
three triggers under its rule. All three frozen keys decode
698 held-out input positions in W4/E5.

## Unrestricted warm-ups

Allowing an unrestricted number of trigger applications yields
the following exact sets of initial orders for every nonzero
stride and read width of at least two.

| Trigger | Reachable starting decks from numeric order |
|---|---|
| SWAP01, REV27, REV_TAIL | Every permutation |
| REV37, FARO82, MONGEAN, INV83 | Every even permutation |

Write the unit rotation as R and the stride-free base trigger
as B. Since the ordinary stride generates R, adding or removing
a rotation on either side of the trigger leaves the generated
group unchanged. Inverse moves are positive powers of the
generators, so the group equals the set reachable by unrestricted
words in the actual two updates. The recorded words and powers
produce a single transposition for SWAP01 and a single three-cycle
for each remaining case.

Rotating a transposition of two distinct labels produces a connected
graph of transpositions, which generates the full symmetric group.
For three-cycles the rotated triples also form a connected hypergraph.
Overlapping triples generate all three-cycles on their union. With
two shared vertices, conjugate on the known vertices to adjoin the
third. With one shared vertex, conjugate the new triple to move that
shared vertex, then multiply the two cycles with opposite orientations
to get a triple with two known vertices. The resulting group contains
every even permutation. Trigger parity decides whether it also contains
odd permutations, since the unit rotation is even.

The independent audit reconstructs the deck orders and applies
actual slot updates. It matches 32,540 census values across the
target and controls and replays all 3,090 control body cells.
The group code checks all 581 rule formulas and explicitly
replays the cycle certificates.

All 1,036 Eyes cells were loaded and the data were previously
exposed. Coordinates are zero-based, header-inclusive and
half-open. The exclusions cover only the listed rules and
bounded trigger counts. The group result is a bound on what an
unrestricted warm-up could generate. It supplies no plaintext
or historical key.
