# Coupled repeat constraints for the two-step wheel

Use the N1079 wheel with an arbitrary injective chart, a contiguous
window of K selectors, and exactly two nonzero step values a and b.
Both steps individually prevent adjacent output repeats for all
selectors, so K <= a < b <= 83-K. We permit arbitrary choice of
step at every cell. There is no shared-reset requirement, guessed
plaintext, or tie between panels. The only target is data/corpus.json,
using all 1,036 symbols in the ordinary framing and 1,027 in the
external-first framing. All cells were previously exposed.

## Every occurrence of a symbol in one panel

The chart coordinate of that symbol stays the same. Between two
consecutive occurrences, a choice of wheel steps therefore predicts
the corresponding change of selector slot. For each symbol in each
panel, propagate the entire set of possible selector slots through
successive occurrences. Distinct intervals along one symbol's chain
are disjoint, so the propagation is exact for that chain. The read
window is the same on each occurrence. A gap that is individually
possible can make the next gap impossible.

Test the 1,279 pairs retained by N1079, for every allowed width
via monotonicity. The scan uses every symbol with at least three
occurrences in a panel, 111 chains ordinary and 109 external.
Both framings reject another 188 pairs at all legal widths and
raise the minimum width for 554 surviving pairs.

## Overlapping repeats of different symbols

Retain every 12-cell window containing overlapping repeat intervals
for two different symbols. Deduplicating by equality pattern gives
43 windows in each framing. For each pair and width, enumerate all
2^11 possible wheel step profiles for a window, taking its initial
anchor as zero by rotating the arbitrary chart. Each repeated label
must be readable at every occurrence. Intersect the allowed chart
coordinates, then use a bipartite matching to require a different
coordinate for every observed label. This is exact for an individual
window. A different chart may support a different window.

Both framings reject another 48 pairs and raise the minimum width
of 309 survivors. Of the original 3,321 step pairs, 1,043 remain
after all three filters. At width 23, 435 remain, down from 501
after the independent-lag check. The pair (41,42) still survives
at its sole legal width of 41.

The complete finite budgets were all repeat chains and the 43
defined equality patterns for each framing, without solver time
or node caps. The compiled window checker retains all 378 windows
from three generated physical controls, including one at width 41.
The independent checker rebuilds both window inventories, verifies
every claimed width increase and exclusion by explicit selector
sets or nonrecursive step enumeration, and verifies the input
and source hashes. Coordinates are zero-based, header-inclusive
and half-open. Surviving pairs pass these necessary tests only.
No common chart, compact controller, or plaintext has been found
for the remaining instances.
