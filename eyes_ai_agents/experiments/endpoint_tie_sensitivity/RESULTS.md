# Front/back rank sensitivity to plaintext ties

The no-tie linear relaxation is feasible in both framings.
The trimmed registered family and the Caboose family each
fail separately. In fact, these smaller subsets each fail
on their own, for both framings and gap choices.

- Registered E2 windows beginning at raw39 and raw74.
- Registered E4/W4 windows beginning at raw68 and raw71.
- The within-E2 part of Caboose.
- The within-W1 part of Caboose.

The two registered windows and the Caboose column groups
are disjoint as lists of generating groups. Therefore at
least three generating groups must be removed in the joint
relaxation. The two within-panel Caboose failures may share
column groups and are counted once for this bound.

The five-second optimization runs found joint witnesses
after removing 14 groups for gap 11 and 11 for gap 12,
in either framing. All were feasible rather than optimal.
The independent audit replays their ranks and checks the
limited native bounds where it can. Two such Z3 bounds
timed out. The stronger three-group lower bound comes from
the separate hard feasibility tests, not the optimizer.
The individual-group scan found 84 compatible and three
unknown cases, with no individual exclusion.

This counts groups in the specified repeat-rank relaxation.
The witnesses do not give physical deck keys. The full
1,036-cell corpus was previously exposed.
