# Small path components of alternating opposite swaps

Jointly tracking two- and three-slot paths removes 180 previously
viable common-phase settings at maximum width in each header
treatment. It removes eight of the mixed-phase settings in each.
The remaining settings pass a necessary test only.

Remove the alternating rotation by working in stationary slots.
For opposite swaps, edges of phase zero and phase one occupy
different edges of the same 83-slot cycle, ordered by steps of D.
There are at most 82 occupied edges, so all components are paths.
The low endpoint of a phase-zero edge emits, and the high endpoint
of a phase-one edge emits. A component evolves only when one
of its own labels appears in the output. Its chronological trace
is therefore completely determined by its starting labels and
the projected ciphertext, keeping the original tick parity.

For each N1121 survivor, intersect the marked-card root domains
for the proposed starting phases and check a shared root
matching. Then check that every two-slot component has some
ordered pair of labels that fits its entire local trace in the
associated panels. The second pass also checks every three-slot
component. Distinct components' candidate tuples can conflict,
so this is a relaxation. A mixed phase assignment uses the
appropriate translated slot geometry for each of its two
groups. The phase assignments are all searched until a survivor
is found in the relevant class or none is left.

| Scope | Shared phase before → after | Mixed phases before → after |
|---|---:|---:|
| Raw 0 retained, maximum | 680 → 500 | 860 → 852 |
| Raw 0 external, maximum | 680 → 500 | 876 → 868 |
| Raw 0 retained, width 37 | 148 → 110 | 370 → 338 |
| Raw 0 external, width 37 | 148 → 110 | 390 → 350 |

The two new physical controls include one common-phase chart
with three-slot paths and a mixed-phase chart with two-slot
paths. Both retain their generating settings. The independent
audit physically replays 54 small-component panel traces on
them. It also independently verifies all 824 eliminated
common-phase setting/phase cases across the two frames and
width scopes. Neither mixed-color three-slot path has any
ordered labeling that fits all nine panels with a common
starting phase. That gives the common-phase certificate before
even applying the restrictions on root slots. The mixed-phase
counts come from the native scan and are not independently
re-enumerated.

The sole target is the exposed full 1,036-symbol corpus and its
explicit raw-0-external view. Coordinates are zero-based and
header-inclusive. There are no assumed equal inputs. Source,
corpus, prior setting list and planted keys are hash-bound.
No full Eyes keys were found by this projection test.
