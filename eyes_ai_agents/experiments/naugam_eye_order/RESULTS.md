# Starting decks sorted by visible eye directions

Test an initial circle sorted lexicographically on the
three base-5 eye directions, with arbitrary coordinate
precedence and direction ranks. Sort the 83 observed
trigrams only. Every circle can start at any phase.

| Starting-order policy | Offsets | Raw0 included | Raw0 external |
| --- | --- | ---: | ---: |
| Same direction ranking on all coordinates | All D,S | 6 | 7 |
| Independent rankings | D33 S8 K41 | 4 | 6 |

The numbers are the exact deepest prefixes reached in
every panel with one common reset and a universally
no-double window. Both families fail well before the
16-cell calibration boundary. The common-rank search
tested 4,900,320 offset/order tuples before phase; the
independent-rank search tested 2,073,600 order tuples.
All 83 phases were handled by exact phase intersection.

Under the supplied offsets, arbitrary separate starting
phases in all nine panels extend the exact raw0-external
bound only to eight. This rules out any header-to-phase
function within this fixed circular ordering family at
K41. It permits phases that have no common rule.

Drop the no-double guarantee and allow any head set.
For D33 S8 with independent direction ranks and common
reset, the exact minimum distinct support is 82 with
raw0 included and 81 with it external. The minimum
contiguous window is 82 in either framing. These are
replay bounds, without a language interpretation.

All plants recovered their actual parameter tuple or
order, and their physical key replayed the full panels.
The common-reset plants preserve the observed prefix
tree. The independent-phase plant preserves panel
lengths and supplies an actual varying-phase key.
The independent checker reproduced all prefix
cutoffs and both full-corpus support minima.
Literal deck replay checked extremal witnesses.

The exclusions are for the specified eye-direction
starting orders. The arbitrary-permutation key remains
open. All 1036 cells loaded and previously exposed.
Raw coordinates zero-based, header-inclusive and
half-open. Inputs, plans and scripts are hashed.
