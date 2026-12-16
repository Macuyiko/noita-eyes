# N2173?2175. When must the shuffle change inside W1?

All positions raw zero-based header-inclusive. Previously exposed.
The 47 repeat-supported same-phase links are those of N2171. The
stronger hypothesis also equates all four inputs W1[i], E2[i+5],
W1[i+30], E2[i+40] for each i in [32,57). No plaintext established.

## A ten-step obstruction from one weak equality

Assume a fixed readable set, a position permutation after each emission,
and that the emitted card is always sent outside that set. W1 reads 64
at 59 and 62 at 89. If these two inputs are equal, the cards occupy
the same position in their respective states. Suppose the ten updates
at [59,69) and [89,99) are identical, step by step. At 68, 64 is
emitted again, so its slot after that update is unreadable. Card 62
must occupy that same unreadable slot at 99, yet it is emitted there.
Contradiction. The argument also works from the tie at 54/84 with
15 updates. This rules out purely periodic updates of period dividing
30 after a setup-only change, under the guard. The observations alone
do not establish the guard or the input tie. N2171 already shows the
weak links alone can fit without guard or any change.

## N2173. Single trigger

For physical tests each input reads its corresponding position. Rotate
left one except on head 0, which selects a fixed arbitrary permutation.
No possible input pair may yield a double. At most 37
freely chosen head indices (ordinary heads must not land
on readable positions). Full W1 and E2 [0,end), independent initial decks.
A trigger is a read of head 0. With exactly one trigger, 17/20 sites
in the two W1 ranges work. Only 59,64,89 are impossible, each tied
to another input. All 17 generated examples replay without pinned keys,
and a global renaming gives the same status vector.

All 25 strong columns fail. Dropping one column never suffices.
Enumerating drops among the 15 columns not already equated by the
anchors, exactly five choices of trigger and two drops work:
60 or 61 with {32,46} or {46,55}, and 62 with {32,46}. All replay.
A short reason for 46: W1[22]=W1[46]=13, E2[51]=E2[109]=63.
If the heads at 46 and 51 agree, the heads at 22 and 109 differ
by 24+58=82 modulo 83. They are neighbors, both ordinary, impossible.

## N2174. Two triggers

The same W1 proof restricts at least one trigger to the 20 sites.
There are 4210 distinct two-cell schedules left in the 221 cells.
Between triggers, label positions shift by a known amount. Equal inputs
give modular differences between segment-entry positions. Propagate
each connected component. Reject contradictory cycles, duplicate
slots, ordinary reads of the trigger slot, or adjacent readable heads
after an ordinary landing. Exactly 18 survive. Each has one trigger
per panel. All 18 replay using a common exceptional permutation:
W1 60 or 61 paired with E2 63 through 71 inclusive. The keys use 32?37
heads. Thus two is sharp with independent roots under all 25 columns.

## N2175. Common starting deck

E2[27]=W1[28]=52. If both panels started identical and their first
updates through raw27 all matched, E2's emitted card would be unreadable
in W1 at 28. Hence a trigger is necessary by 27, in addition to the W1
late obstruction. No two-trigger solution above has one so early.
The direct two-event check from
raw0 and raw1 excludes all 1120 and 1080 early/late pairs respectively.
It does not rely on extending the private raw0 result
to a different starting convention.

Three triggers suffice. Common root, W1[25], W1[60], E2[67] or E2[71]
for raw0, and W1[25], W1[60], E2[71] for raw1. The solver tried 12
three-event schedules at 20000 conflicts each, six UNSAT and three
unknown. This is attainment, not uniqueness. The ordinary moves,
exceptional shuffle, positions and alphabet of each recovered key
were rechecked by forward card positions. None admits all of even
one of the seven other panels with the same alphabet. These are fitted
two-panel keys only. Unused compatible heads were not added.

Scripts via uv run --no-project --with python-sat python -B experiments/NAME.py
in order late_guard, late_full, late_pair (uses late_two), late_audit
(uses late_common and late_joint), late_bounds. Adjacent JSON records
hashes, keys and results. The SAT models use segment origins, disjoint
slot constraints and one shared permutation. Inconsistent partial deck
assignments are cut by tracing cards through the proposed permutation.
No independent UNSAT proof checking.

