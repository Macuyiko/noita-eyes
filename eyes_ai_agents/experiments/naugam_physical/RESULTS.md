# Physical replay of Naugam's supplied parameters

At D=33, S=8, K=41, literal decks reproduce all 56 cells of
W1[40:96), including the four intervening bridge cells.
One witness ties every read head across the two 26-cell
copies. Two other witnesses fit the policies that leave
the two gap heads free, one for each gap. The solver uses
the same swap for every card at each step and permits an
arbitrary entry deck at raw 40. The independent auditor
replayed all three witnesses against the raw cells.

The three frozen decks extend only a few cells outside
their fitted span:

| Fitted policy | Backward cells accepted | Forward cells accepted |
| --- | ---: | ---: |
| All 26 pairs | 3 | 0 |
| Gap 11, 24 pairs | 0 | 1 |
| Gap 12, 24 pairs | 1 | 1 |

Backward decoding derives the only possible previous head
from the emitted card's location in the post-swap deck.
The inverse replays the entire planted data back to its
actual initial deck. The flanks were previously exposed
and were unused by the bridge solver. None of these decks
extends to all of W1.

The three full-W1 solves, including raw0, all returned
UNKNOWN at 60 seconds. Nine-panel common-reset calibration
on raw0-included and raw0-external two-thirds prefixes
also returned UNKNOWN at 45 seconds each. The co-rotating
solver passed tiny brute-force comparisons and produced a
deck matching all 96 planted training reads. That fitted
deck failed the first reserved read in all three planted
panels, so key recovery capability was not demonstrated.

A decoder-driven first-appearance search passed tiny
brute-force comparisons, then exhausted its two-million
node budgets on the planted and both target calibration
cases. Its deepest accepted simultaneous prefixes totaled
55, 96 and 122 cells respectively. No deck was recovered
by that search. Native timeouts and capped searches do
not exclude the named parameters.

All 1036 corpus cells were loaded and previously exposed.
Coordinates are zero-based and header-inclusive. A local
physical witness shows compatibility of the particular
repeated-head hypothesis, without selecting the gap,
mapping heads to language or supplying a full key. Input
and program hashes are stored in each result file.
