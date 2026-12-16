# N408. Two-swap recovery with explicit return constraints

This run shares identical prefix transitions, imposes all applicable
lag-two and lag-three equivalences, and includes the P4 head-merger
exclusions. A blind small physical fixture yields a compatible key.
A repeated-card fixture is unsatisfiable. Independent physical
simulation checks both shortcut equivalences on 128 planted decks.

The nine 36-symbol body prefixes produced UNKNOWN after 45 seconds
with 7292 assertions. The full 1027-symbol body produced UNKNOWN after
120 seconds with 50,407 assertions. Neither run returned a key.
The full assertion count is close to the original because prefix
sharing removes constraints while explicit shortcuts add them.
This run does not isolate the performance effect of either change.
Full 1036 cells loaded, raw0 external, all data exposed. No alphabet
cap, recovered plaintext, or mechanism exclusion.
