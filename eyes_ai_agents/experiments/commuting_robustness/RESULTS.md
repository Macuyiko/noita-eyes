# N414. Robustness of the arbitrary-reset commutation exclusion

The N413 certificate uses runs supported by 43 equality groups
per policy. Removing all those groups yields no disjoint square
within the frozen depth-three search. Removing one of the 43
groups at a time gives a verified alternate square for 41 of
43 deletions under either seam repair and 36 of 43 under full139
with potentially switched reads omitted. Deleting any group
outside the original support leaves the original proof intact.

Both repairs remain unresolved after deleting either group 87
or group 88, which each tie several late-panel positions to
early ones. Full139 has five additional unresolved deletions
in the W4/E5 alignment, groups 123 through 127. Group numbers
are zero-based indices in the exact policy artifacts. A search
with no square gives no compatible key and no proof that the
removed group is necessary to every possible contradiction.

The checker replays all 118 alternate squares directly, including
every equal input in the supporting runs. All 1036 cells loaded,
raw zero external, all data exposed. No statistical inference.
