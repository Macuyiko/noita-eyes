# Alternating opposite cuts in swap-and-rotate

With a fixed swap offset, alternating equal right and left cuts cannot
explain the Eyes under the universal no-doubles condition. For a shared
starting phase, this holds for **any fixed read layout**. For private
starting phases and a shared initial deck, it holds for **every
contiguous read window** in both header treatments. Reversing the swap
offset as well leaves settings that pass the necessary tests.

## The shared-phase obstruction

Consider a stationary coordinate system that removes the running
rotation. The two cuts sum to zero, so there are only two stationary
head sets. Write them as A=R and B=R−S, with passive partner sets
C=A+D and E=B+D for the fixed swap offset D.

Universal absence of doubles gives A∩E=B∩C=∅. The card just emitted
must land outside the next head set. Every triple among A,B,C,E
therefore has empty intersection. Also |A∩B|=|C∩E| and
|A∩C|=|B∩E| by translation. The total number of touched slots is

    4|R| − 2|A∩B| − 2|A∩C|.

This is even. On the odd 83-slot deck at least one initial
card is outside the touched set and cannot be emitted. The two
starting phases can leave different slots out. The parity
argument by itself does not rule out assigning panels to
different phases.

## Private starting phases

For each allowed swap and rotation setting, inspect the maximum
contiguous read width satisfying no doubles in both phases.
Any smaller window for the same setting is contained in that
window up to rotation of the deck. The separate width-37 rows
use exactly that width. This covers both equal and opposite
swap offsets in the two phases.

For each panel and starting phase, propagate the possible locations
of every observed card backwards. For a nonemission the card may
stay or receive the passive swap. Always permitting it to stay is a
safe relaxation at small widths. Intersect the possible starting
slots over all panels for a proposed phase assignment and require
a perfect matching to one common initial deck. Different projected
card trajectories can choose inconsistent intermediate heads, so
passing is only necessary. All mixed-phase assignments are tested
until a compatible root matching is found or the set is exhausted.

| Swap offsets | Width | Raw 0 retained, shared/mixed | Raw 0 external, shared/mixed |
|---|---|---:|---:|
| Equal | Maximum | 0 / 0 | 0 / 0 |
| Equal | 37 | 0 / 0 | 0 / 0 |
| Opposite | Maximum | 680 / 860 | 680 / 876 |
| Opposite | 37 | 148 / 370 | 148 / 390 |

Counts distinguish the settings surviving with at least one common
phase or with a genuinely mixed assignment. The two columns can
overlap. The independent implementation works in the stationary
frame and verifies all 28,156 setting/framing checks, including
every reported mixed witness. A small exhaustive check covers 2,750
no-double arbitrary read sets on odd decks. Two physical controls,
one per swap rule, retain their known settings and replay all 2,063
body symbols forward and backward. These are compatibility checks,
without blind recovery or a prediction split.

The full, exposed 1,036-cell corpus is the sole target. All 83 labels
occur when raw 0 is omitted as well. There are no hypothesized input
equalities. Positions are zero-based and header-inclusive. Corpus,
source and control keys are hash-pinned. The opposite-offset family
has no recovered key or plaintext here.
