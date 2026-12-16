# N2163. How often must a shuffle depart from a common permutation?

All nine exposed panels, raw [0,end) or [1,end), no plaintext ties.
Assume a shared initial deck, a fixed set of readable slots H, emission
from H, and an update sending the emitted card outside H every time,
including the final update. Merely observing no doubles is insufficient.
Choose ANY fixed reference permutation P of the 83 slots. Each actual
update costs the number of old slots whose destination differs from P.

**At least 69 total cost** in either framing, even with adaptive updates.
This counts card movements, not time steps. For example, 23 updates
moving three slots differently could pay 69, before further constraints.
It does not establish that this budget suffices.

## Proof and reproducibility

A card starting on a length L cycle has the same position in every
panel at equal times modulo L until that panel first moves it differently.
If it appears in panel A at t and B at u with u = t+1 modulo L, it
must be outside H immediately after t and inside H before u.
Thus it departed in A through t or in B strictly before u. This includes
A=B. At local u=0 only the first option exists.

For each card and length, union one panel mask per such disjunction
in all possible ways and take the minimum population. Each distinct
(card,panel) departure costs at least one. For deterministic updates
from a common state and injective fixed heads, a shared output prefix
forces identical updates through that prefix. Charge the whole matching
prefix group in that variant. For adaptive updates charge just the panel.

Assign cards to cycle lengths at minimum summed cost by bipartite
matching. For one cycle the sum is 69. To bound all other partitions,
branch on successive largest lengths. Each unassigned slot gets the
cheapest cost for its card over all remaining possible lengths. Prune
when this lower bound reaches the claimed floor. The adaptive pass
certifies 69 across all multi-cycle partitions. With deterministic
prefixes, the multi-cycle floors are 76 and 74 respectively. The JSON
records nodes and prunes, per-card costs, and explicit scans up to four
cycles. Eight generated deterministic guarded decks check the costs
at their true cycle assignments against actual distinct departures.
No fitted key, unseen validation or statistical claim.

## Three-slot changes

For deterministic raw1, E1/W1/E2 agree through raw7 and E3/E4/W4/E5
agree internally through raw7. The former emit 29 at 7 and the latter
at 8. At least one group must use a nonordinary update by 7. If each
exception changes exactly three slots, its first such update charges
three distinct cards in the whole group. For an 83-cycle, forcing
each group into each card's departure mask and taking the three
cheapest increments gives 0+1+1 or 1+2+2. Thus at least 71 cost,
so at least 24 exceptional updates. For several cycles 74 already
requires 25. Raw0 retains the general 23 bound. Counts sum over
panel steps, including copies. These are necessary conditions only.

W3[13]=W3[97]=48 and W3[24]=W3[108]=11 give local checks for an
ordinary 83-cycle even with private starts. The corresponding cards
must deviate during updates [13,97) and [24,108) respectively.
One update may do both. In E3 the gap of 82 for 47 at 20 and 102
also forces a deviation, here in [20,103) including the second update.

Run uv.exe run --no-project --with scipy python -B experiments/ordinary_departures.py
for input, code and plant hashes plus the numeric certificate in ordinary_departures.json.
