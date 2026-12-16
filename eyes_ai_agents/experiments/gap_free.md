# N2154. Free binary schedules through a shared start

Raw zero based, half-open. All data exposed. Fix N2152 rows and 37
colored heads. Universal no doubles. Reset at raw 1. Use the N2151
three-distinct-gap-word hypothesis and repeat-supported input ties.
Only necessary projections of absent passages are imposed. No claim
that E2's second copy can actually be completed.

## Joining early passages

N2151 gives two head tuples for columns 0,1,2,4,5,7,8,10. Enumerate
the ten preceding binary updates and four possible gap words. A card
read at -9 returns at 4, determining its input. Enumerate head pairs
for the returns -10 to -2 and -6 to 11. Join the two copies on these
five heads. The pair -6,11 must allow at least three gap words across
the possible six-update leads. Both prior physical early schedules and
their actual five heads are recovered.

This leaves 1125 and 988 ordered class schedule pairs for E2[35,57)
and W1[30,52). Prepend all 1024 x 32 class bridges from a common raw
25 deck. Of 69238784 candidates, 15450421 allow card 13 in W1's
middle gap class given its fixed E2 read. This is a one-way membership
check. N2153 traced a second fixed placement back from W1's later
copy. Its stronger rejection fraction is not comparable directly.

Cross-check 49,19,47,48. Intersect entry-slot domains for every label,
pin all tied heads and require a matching. 3305 + 2652 distinct early
schedule pairs survive, only 13 with different aligned 22-update words.
This skew already dominated the candidate generation. No evidence that
the true schedules match. These local fits do not require actual late
copies. The 100 million bridge cap was not reached.

## Continuous W1 and common opening

Restore every tied-head choice per surviving pair. Trace 13,64,6 over
W1[52,64), join a late path on 13 at 74 and 64 at 68 and 6 at 65.
Require the late reads and matching through raw 82. The resulting 1014
records represent 673 distinct earlier schedule pairs. The exploratory
full counting runs for the opening and W1 suffix were stopped to avoid
materializing large lists. No exclusion from them.

For each core take the first success, trying a single feasible backward
opening per record and extending W1 to its end with the 54/84 and
59/89 ties. Complete a deck by matching and replay literal card moves.
Both decks replay W1[1,103) and E2[1,57), using 31 and 32 heads. All
repeat-supported ties within those intervals hold. The late W1 copy
also shares its specified heads with the early copies. No numerical
card chart, language or plaintext is inferred.

## Retrospective extension

Freeze the 66 used card placements of each deck. At raw 3 the six
panels outside E1,W1,E2 need 49. It lies at 46 or 45 respectively
and was already used, so neither deck can emit it. Allow any assignment
of the other 17 cards. First impossible E1 cells are 25 and 26,
and E2 fails at 59 and 57. This rejects only these placements.

Run gap_free.py, gap_next.py, gap_one.py and gap_eval.py in experiments
in order from repo root with uv.exe run --no-project --with numpy python -B.
The last two use gap_past.py and gap_end.py. Companion JSON includes
hashes, schedules and replay keys. Counts are conditional, not independent
trials. No recovery of a secret or unrestricted family exclusion.
