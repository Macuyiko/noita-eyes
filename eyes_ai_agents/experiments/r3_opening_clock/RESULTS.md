# Cross-branch opening matches and the R3 clock horizon

Across the three predefined panel groups, the Eyes contain **17
same-offset matches** in raw [3:25) after excluding each pair's
original shared prefix. The independent uniform-pair phase
expectation is 8.55. But **56 of 484** group-phase assignments
produce at least 17, and some reach 29. In raw [37:59) there are
6 same-offset matches against an expectation of 7.82. The early
window has an excess under this definition, with substantial
overlap with phase controls.

The groups are E1/W1/E2, W2/E3/W3 and E4/W4/E5. This definition
has 555 eligible early comparisons and 594 late comparisons. It
differs from the exploratory counts of eight matches and about 2.5
expected. Rotating the post-fork slices keeps their symbols and
their cyclic order. Group phases are shared across pair comparisons,
with each phase difference taken modulo the corresponding slice
length. This retrospective check leaves other opening effects
uncontrolled and does not supply a significance claim.

The exact R3 calculation yields a stronger constraint. With a
common starting deck before raw 1, **some panel must trigger at
or before raw 8** for every tested normal stride. This holds for
both widths, 27 and 37, with the arbitrary initial deck and trigger
permutation left free. Before the first trigger, every visible
label must occupy one of the non-trigger head slots shifted by
the normal stride times its position. Intersecting those slots
across all appearances gives a bipartite matching problem. The
last possible all-normal prefix has a matching, and the next
position has a Hall-deficient set of labels.

| Panels sharing one initial deck | First position that cannot extend the best all-normal prefix, width 27 | Width 37 |
|---|---:|---:|
| All nine | 8 | 8 |
| E1/W1/E2 | 25 | 28 |
| W2/E3/W3 | 12 | 12 |
| E4/W4/E5 | 23 | 30 |

For the group rows, an independent initial deck is allowed for
each group. They are diagnostics of where incompatibility comes
from. The stride ranges exhaust normal moves for which no
adjacent double can occur regardless of the next head. Allowing
incidental absence of doubles, private resets or a different
normal clock is outside that claim. The result bounds the first
trigger somewhere among the nine panels. It does not identify
the trigger's panel or the later state schedule.

The audit independently replayed all 968 phase assignments,
54 pair slices, and 172 clock-boundary certificates. Both
full-shape arbitrary-deck controls keep their planted all-normal
prefix, and their one-cell negative controls stop precisely at
the injected contradiction. All target windows were selected
retrospectively. Coordinates are zero-based, header-inclusive and
half-open. The corpus, experiment and receipts are hash-pinned.
