# N2198 — One proposed input match forces seven special reads

All positions zero-based and header-inclusive. Ranges are half-open. All panels previously exposed, no prediction split. Only data/corpus.json full. This is a conditional deduction, not an identified cipher.

## Assumptions

A common deck of 83 distinct cards and a fixed arbitrary set of readable indices. Reading slot h emits its card. Every ordinary read moves old slots by -1 modulo 83. One particular slot instead invokes the same arbitrary permutation after emission. At most one ordered input pair can produce adjacent identical outputs. The proof only counts such pairs starting with an ordinary slot, so the exceptional slot's own double risk can even be ignored. No alphabet cap or numeric order of labels is used.

Assume W1 ordinary on [0,43), E2 ordinary on [0,54) and just one hypothesized input match W1[42] ~ E2[47]. No other equal messages, alignment links or stutter assumptions. For the four-panel argument by itself E2 [0,51) suffices. The timing assumptions hold in all 17 N2197 fits.

## Why openings must split

Let r(c) be the initial slot of card c. An ordinary run reads r(c)-t at time t. The match gives r(64)=r(48)+5. E2[33] reads card 64 and E2[29] reads 48. Their inputs are x and x-1, where x=r(64)-33. Thus whenever two readable slots are consecutive and the upper slot is ordinary, the upper slot must be x. This uses the possibility of a double, never an actual adjacent double in the data.

* Each of E3, E4, W4 and E5 reads 29 at 8. If no special read precedes 8, W1[7] on 29 must use x. Then W1[25] uses x-18 while E2[50] uses x-17. This makes a second possible pair. Each panel therefore needs a special read in [0,8).
* W2[24] and E2[23] both read 49. If W2 reaches 24 without a prior special read, E2[23] uses x. E2[36] then uses x-13 and W1[42] uses x-14, impossible. W2 needs a special read in [0,24).
* W3[35] and E2[36] both read 49. If W3 is ordinary through 35, W3[35] uses x. E2[53] then uses x-18, adjacent to E2[50] at x-17. W3 needs a special read in [0,36).

## Why a second special read is necessary

The four panels E3, E4, W4 and E5 have distinct initial cards. At most one can start with the special slot. The other three or more then read identical cards on [1,8), so their decks stay synchronized through entry to 8. All have already used the special slot. Assume a synchronized trio now uses only ordinary updates through the last position in its row below.

Two appearances of one card a time difference of 1 modulo 83 apart put the first read at x. A third read of it at t then has slot x + first_time - t. Each table entry gives the card, two appearances and a third read, followed by its implied offset from x. In every row these offsets are consecutive and the upper one is nonzero. That forces a second ordinary double pair.

| Trio | First card and reads | Second card and reads | Ordinary through |
|---|---|---|---|
| E3 E4 W4 | 65 E4[85] E3[86] W4[45] +40 | 63 E3[70] W4[71] E4[31] +39 | 86 |
| E3 E4 E5 | 59 E5[23] E3[24] E4[14] +9 | 47 E3[102] E3[20] E3[11] +8 | 102 |
| E3 W4 E5 | 63 E3[70] W4[71] W4[89] +64 | 39 E3[35] W4[36] E3[55] +63 | 89 |
| E4 W4 E5 | 21 W4[97] E5[98] W4[67] +30 | 43 W4[75] E4[76] W4[46] +29 | 98 |

Hence at least one additional special read is required in [8,103) among these four. Together the six panels require at least seven reads, counting shared actions separately by panel. If no special header occurs among the four, the E3 E4 W4 row already forces another by 86. These are upper deadlines, not claimed sharp. More generally the table rules out these common ordinary stretches for any shared entry deck at 8.

Under the one-pair condition and the single match, any at-most-once-per-panel scheme therefore has to use a special read in W1 [0,43) or E2 [0,51). This does not exclude earlier updates or multiple special reads.

## Checks

Run once_rank.py then once_branch.py with python -B. The local difference graph counts 2161 out of 12376 W1/E2 timing pairs (including omitted events) passing necessary checks with 47 links. Of those 752 have a>42 and b>50 and are now excluded for the at-most-once family. This enumeration is supplementary. The proof does not depend on completeness of the graph filter. It joins components that each force an ordinary double source, checks for slot collisions, and leaves post-shuffle layouts free across distinct event times. It accepts all 17 replayed N2197 schedules. With no alignment links it rejects every table trio for all seven shared first-event times 1..7. It accepts 200 synthetic trajectories with random event times and a known one-pair alphabet. The script enumerates the table witnesses directly and checks the opening offsets. JSON records input hashes and deterministic control seed.
