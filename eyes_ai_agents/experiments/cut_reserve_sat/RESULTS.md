# Common reset excludes the seven smallest cut-and-reverse settings

All seven nonreflected N555 settings are infeasible on the nine
raw[1:15) openings with one common reset and one fixed class per
read slot. They are (5,27), (6,27), (6,29), (7,26), (7,27),
(7,28), and (7,29). Reflection conjugates S to 83-S, so this also
excludes their reflected partners. Together with N553 and N554,
this eliminates every K below 8 in the specified raw0-external
common-reset full-reserve model with automatic no doubles.

The table-based solver took 1.64–3.57 seconds per setting.
After those verdicts, a separate audit built the prefix tree from
literal tuples and used reified arithmetic instead of movement
tables. It reproduced all seven contradictions in 0.10–0.32 seconds
each, with the same CP-SAT engine. This is a cross-encoding check,
without a separately checked solver proof certificate.

The prefix plant, its globally renamed copy, and the adjacent-double
negative behaved as specified. Both positive keys were independently
replayed by literal deck rotation. The fresh 102-eye plant capped,
so the W1 run was withheld. There were no target keys to freeze.
No plaintext equalities were used. The full corpus was exposed, and
coordinates are zero-based, header-inclusive, and half-open. Exact
fixture, input and code hashes accompany the results. This says
nothing about arbitrary starting decks per panel, other reversal
rules, the raw0-included framing, or broader XGAK compatibility.
