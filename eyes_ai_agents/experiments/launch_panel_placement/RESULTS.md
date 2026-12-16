# Launch panel placement

The verified launch executable has one raw direct branch
reference to the Eyes constructor. Its bounded caller graph
reaches that call at VA 0x5a8fe9 and contains 189 instructions,
the same as the current build. All local branch encodings
match. Comparing decoded forms after address normalization
leaves six differences. Three are structure-field offsets or
sizes, and three are addresses. Neither difference set
changes the visible index, parity or attempt-limit tests.

The independent raw-byte audit checks the complete aligned
instruction positions, the constructor call and the two
immediate pins. It also verifies that the six previously
recorded placement scalars and string bytes match across
builds. No launch-specific panel-order clue emerged from
this routine. The upstream seed/global identity and external
callee semantics were outside the comparison.

No executable was run and all 1,036 previously exposed
corpus symbols were retained. VAs and file offsets are
separate from corpus coordinates.
