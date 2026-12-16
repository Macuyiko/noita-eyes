# Head-class-aware search on fresh reversal schedules

The first search found zero projection scores without
physical witnesses. Use each of those fresh seed words
as a starting point, including nonzero-score seeds.
Search over both move groups and the 39 class bits.
An occurrence only supports an initial card slot if
the slot is readable and the head class agrees with
that occurrence's reversal bit. The tied-head score
uses the same class requirement. Exact shared-deck
replay is still required at zero.

Use all eight original seeds, at most 80000 proposals
per seed, with the same split and known schedule gate.
The initial plant and target runs use identical
optimization budgets. The known plant key must score
zero and replay. If blind recovery fails, treat the
target scores as exploratory. No extra resume budget,
language fit or retrospective model change.
