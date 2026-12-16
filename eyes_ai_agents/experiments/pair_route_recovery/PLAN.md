# Full two-eye routing with at most 37 heads

Use a shared reset and one hidden-slot swap after each read.
The pair (previous eye,current eye) selects the destination;
the previous value at the first body read is a sentinel.
The hidden slots are indexed by their initial card labels.
Require at least 46 distinct hidden slots, leaving at most
37 active heads among 83 slots. This is a test point, not an
assumed historical alphabet.

A repeated eye must have an intervening visit to the destination
used by its earlier occurrence. Each initially hidden card must
see its slot visited before its first emission in every panel
containing it. These constraints suffice for exact physical
replay. Use forced return equalities to contract context
variables before solving. One full instance, 120 solver seconds.
A replayable positive and a same-context negative precede it.
Check any key independently and compare the frozen head words
to the unused legacy equalities, as a descriptive test only.

No old solver or language model. All 1036 exposed, raw0 external,
body coordinates for internal paths. No prediction split or
assumption of equal plaintext. UNKNOWN is inconclusive.
