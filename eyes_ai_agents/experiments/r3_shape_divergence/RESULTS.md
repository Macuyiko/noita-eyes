# The Eyes force distinct early trigger histories under a common R3 reset

**At least two panels must differ in their trigger history by raw
position 7.** E1 emits 29 at raw 7 and E3 emits 29 at raw 8.
If their trigger histories agreed through raw 7, their pre-update and
post-update states at that position would be identical. The update
used by E1 must move its emitted label out of the next valid read
window under the structural no-double premise. E3 could then not
emit 29 at the next cell. This argument requires a common reset
and an update depending only on the binary trigger decision.
It is independent of the stride, alphabet width, trigger permutation,
and any common trigger during the first two cells.

Apply that implication to all cross-panel adjacent matches. Each
cumulative graph edge requires its endpoints to have distinct
trigger histories by that time. The exact chromatic numbers of
these graphs give the following lower bounds.

| Raw position through | At least this many distinct histories |
|---:|---:|
| 7 | 2 |
| 16 | 3 |
| 27 | 4 |
| 46 | 5 |
| 71 | 6 |
| 85 | 7 |
| 97 | 8 |
| 103 | 9 |

For example, W2, E3 and W3 must all have pairwise different trigger
histories by raw 16. Up to that point a binary trigger must differ
between panels at two or more positions, since one varying flag
could distinguish at most two histories. The graph results do
not imply that the physical decks cannot re-sync or that the
trigger positions have been recovered. The two proposed paired
opening shapes are consistent with these adjacent-match constraints.

A separate clock matching check allowed an arbitrary common deck
at raw 3 and unrestricted common trigger choices before then.
All nine panels have heterogeneous outputs from raw 3 through the
clock failure, so a common shape there would require ordinary
steps. The relaxed clock fails by raw 8 at every tested width-27
or width-37 normal stride, consistent with the stronger pair proof.

The independent audits verify 42 clock boundaries, 36 first edge
times and all cumulative graph colorings. Each chromatic bound
has an explicit same-size clique, and the physical controls
obey every edge implication. All 1,036 Eyes symbols were loaded.
Coordinates are zero-based, header-inclusive and half-open.
