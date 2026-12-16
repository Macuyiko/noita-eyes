# Two-label suffix constraints on the full-panel R3 controls

The pair constraints rejected branches that passed the individual label
checks, but neither full-panel key was recovered. The maximum coverage
stayed at **308 and 319 of 785 training cells**, the same as N1155.

| Control | Extra pair rejections | Other options narrowed by pair checks | Peak coverage | Runtime after preprocessing |
|---|---:|---:|---:|---:|
| Arbitrary trigger | 211 | 7,175 | 308 | 68.33 s |
| Compact affine trigger | 1,158 | 10,930 | 319 | 61.70 s |

Both reached the 150,000-node cap. The original one-card runs took
56.10 and 49.16 seconds. Pair-table construction took about 1.5 seconds
per case in this environment. The same cap, seven training panels,
untouched reserve, shared shapes and known width, stride and trigger
were used. The shape ties are true by construction on the controls.
The two-label run still recovers the exact decks with schedules supplied.

Each ordered pair is projected through its entire descendant state tree.
The two labels must follow one common update per node. At a split the
same moved slot pair must be feasible on every child. The per-option
search uses these exact relations to remove unsupported unary slots.
It does not maintain a common joint slot assignment across all
chosen pairs and across all frontier subtrees.

The audit verified 97,755 pair states against an independent literal
oracle on the tiny controls. All eight tiny key sets agree with N1155.
Both full generating decks replay independently. No target key was
searched and no reserve was scored for a blind candidate. This
measures the benefit of this particular pair filter.

All nine Eyes panel lengths were retained as the control shape.
Coordinates are zero-based, header-inclusive, and half-open, with
the first raw symbol external by premise. The inputs, code and
receipts are hash-pinned.
