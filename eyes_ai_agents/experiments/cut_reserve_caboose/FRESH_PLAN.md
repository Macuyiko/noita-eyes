# Fresh common-fork reversal schedules under repeat-only ties

Model a common deck at raw 25 of W1 and E2. Each input
reads one of 39 positions, cuts right by 39 and optionally
reverses the reserve according to a fixed bit for that
position. The ten N576 repeat ties require equal heads.
Fit raw W1[25:98) and E2[25:106), freeze before testing
the remaining suffixes. This split is retrospective.

Search reversal words from scratch, never importing the
retained N567 schedules. One proposal changes one move or
the shared bit at all four tied reads. Score the least
number of occurrences that would need different initial
slots for the same eye, plus a common-head penalty for
the tied reads. A zero is a necessary projection, not
a physical key. Only an exact shared-deck solver and
literal replay can certify a candidate.

Eight seeds and 40000 proposals per seed on the actual
data and a planted common-fork trace with identical spans
and equality locations. Also validate the known plant
schedule with the exact solver. Blind recovery is the
gate for interpreting search failure; target scores are
exploratory if it fails. Run the same budget on a control
with the planted cards globally relabeled and check score
invariance with identical seeds, using two seeds as a
mechanical spot check rather than an independent null.
No expansion of caps after seeing results.
