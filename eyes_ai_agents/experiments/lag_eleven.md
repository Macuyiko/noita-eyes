# N2237. Seven W1 matches predict 11 at raw 31, observed 19

Raw zero-based header-inclusive coordinates. All target data previously
seen. This is a retrospective implication. No alphabet order, generator,
slot count or numerical interpretation of the labels is assumed.

Read slot h, exchange h with the previous input slot, then apply a fixed
permutation A of all positions. The readable slots H satisfy A(H) disjoint
from H, the universal no-double guard. W1 and E2 share a deck and previous
index before 25, as required by a common raw 1 reset and their identical
prefix. Allow even a free entry to W1 at 58. The only hypothesized input
matches are W1[32,39) = W1[62,69). They are not established plaintext.

## The forced card

1. Write u for W1's input at 25. E2 emits 52 at 27 while W1 emits 52 at
   28. As neither emits it at 25, it must occupy their shared previous
   slot before 25. Otherwise it avoids both swaps, is necessarily hidden
   at 26 to permit E2's read, and is readable on both sides at 27, preventing
   W1's read at 28. So in W1 it leaves 25 on path u, A(u), A^2(u),
   A^3(u). Both middle positions are hidden, first by the guard and then
   because it must be readable at 28. Thus h28 = A^3(u).
2. At 26 the emitted card **11** goes into previous slot u before A.
   It follows the very same path one step later. Before 29 it is in h28.
   W1 emits 81 at 29, moving 11 to h29 before A. At 30 the emitted
   card 21 in turn goes to h29. Hence before 31 card 11 occupies A^2(h29).
3. Compare card 21 at W1[30] with card 64 at W1[60]. The former is
   readable, the latter hidden after being emitted at 59. Swapping within
   H preserves this distinction, so the positions differ at 31 and 61.
   At 31 card 21 is hidden. The swaps there cannot bring the cards to
   the same position, since a readable card cannot be swapped into a
   hidden slot. Thus they still differ at 32 and 62.
4. At 38 and 68 the two cards are read from a common input slot. All moves
   from 33 through 37 match those at 63 through 67, including previous
   inputs. By invertibility, the positions must agree just after 32 and
   62. Neither card is emitted there. The only way to merge distinct
   positions is for both swaps to move the respective card from the
   previous slot to the common current slot. Thus at 32 card 21 occupies
   h31 = A^2(h29). Step 2 says this slot held 11 at 31. W1[31] is 19.

This rules out the entire N2236 four-copy hypothesis for this mechanism,
even if the approaches, bridges and all input values are refitted.
It does not rule out the 60 repeat-supported ties alone.

## What remains with just W1[33,39) = W1[63,69)

Card 21 cannot be moved by the swap at 32, as that would require the
same false prediction. If the positions still differ at 33 and 63 they
must merge in the swaps at 33 and 63. This would require 21 in h32
at 33. Its path A^2(h29) at 32 would then be hidden. Card 11, one
step ahead, would be in A^3(h29) = h32 at 32, contradicting W1[32]=0.
Thus the positions must merge at 32 and 62. Only 64 moves in those
swaps. This forces h62 = A^2(h29), h61 = A^3(h58) and h32 different
from h62. The latter return passes through two hidden slots because
the first is guarded and the second must lead into H.

For S=37,38,39, lag_eleven.py constructs local physical examples with six
matches and all real observations, and seven matches changing only W1[31]
to 11 in a generated control. W1[25,39) and E2[25,28) share an entry and
previous index, W1[58,69) is independent. Sixteen seeds per case, 20000
proposals maximum each, 96 verified replays. No continuous full fit implied.

## Independent two-input rejection of the old rotation-38 sequence

Work in coordinates undoing the accumulated rotations from 25. The N2236
inputs 23 at W1[40] and 30 at E2[38] both read virtual slot 34. At its
first read in either panel, it must still hold the original label unless
a previous swap deposited an emitted card there. Such a deposit could only
occur at a time when this virtual slot lay in H. It would cause a repeated
label among the possible read dates through the queried date. The lists
are W1 (29,30,81,19,25,21,47) and E2 (69,52,48,80,64,3). Each is repetition
free and their intersection is empty. No common original card exists.
This second argument requires neither the later W1 copy nor any alignment.

The exploratory SAT search in lag_fork.py returned UNSAT on the fitted
sequence. The planted blind test capped at 30000 conflicts. Core reduction
then a separate two-input test suggested the above argument, which is
checked directly without using solver status. Run python -B
experiments/lag_eleven.py for the lists, controls and hashes.
