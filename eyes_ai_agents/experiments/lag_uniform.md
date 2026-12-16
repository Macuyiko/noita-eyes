# N2234. What a uniform previous/current swap predicts at the fork

All nine raw bodies [1,end), zero-based header-inclusive. Common reset,
no alignment hypotheses, labels never used as numbers. All target exposed.
Emit from h, exchange h with the previous input slot p (skip on first read),
then apply one fixed permutation A on 83 positions. Every pair of inputs
must avoid doubles, so A maps the entire readable set H outside H.

## Three hidden cards, no key search

W1 and E2 have identical bodies through 24 and share the same deck before
25. Call the slot used to read 1 at 24 p. Call the slots about to emit
29 and 69 at 25 u and v respectively. Card 52 is emitted in E2 at 27
and W1 at 28. It must occupy p just before 25.

Indeed, if it avoided both swaps at 25 it would occupy the same position
in both decks at 26. It must be outside H at 26 to be readable at 27 in
E2, hence neither swap at 26 could touch it. It would be readable in W1
at 27, preventing the read at 28. Since neither 29 nor 69 is 52, only p
is possible. The argument also covers an optional swap of these same two
slots provided at least one branch swaps. The next deductions assume both.

All cards starting in H at 25 are outside at 26. Hence E2 reads 52
from A^2(v). In W1, A^2(u) must still be outside H to permit the read
from A^3(u) at 28. Thus in W1 at 27 the E2 input would emit 69.
In E2 at 28 the W1 input would emit 29. Both counterfactuals apply to
E1 as well, since E1 shares the prefix and emits a third label at 25.
These are testable hidden deck requirements, not unseen ciphertext predictions.

## Contiguous H and right shift S

With H = 0..K-1 reflect to take K <= S <= 41. The two returns above
require 2S >= 84-K and 3S <= 82+K (3S must wrap). Hence K >= 18.
For K=37 the only candidates are:

| S | W1 input at 25 | W1 at 28 | E2 at 25 | E2 at 27 |
|---|---|---|---|---|
| 37 | 0..8 | 28..36 | 9..36 | 0..27 |
| 38 | 0..5 | 31..36 | 7..36 | 0..29 |
| 39 | 0..2 | 34..36 | 5..36 | 0..31 |

The rotation exclusions alone also follow from ordinary observed lag-2 and
lag-3 repeats. If a card emitted at i repeats at i+d for d=2 or 3, its
new input is A^d of the input at i-1. It cannot be disturbed at i+1, and
any swap affecting it at i+2 would prevent a read at i+3. This gives
five lag-2 and nine lag-3 constraints with previous input available.
The fork adds two such input relations without within-panel repeats at
those offsets. No exclusion for sparse H or independently chosen shuffles.

## Negative result on initial deck filtering

In rotation-free coordinates, a first emission off its native path requires
an earlier read of the neighboring slot x+S by two reads before emission.
The earliest read of a virtual slot either emits its initial label or one
deposited there following an earlier read of its own neighbor, which would
make the label a repeat. Recursively relax the latter to an earlier deadline.
Propagate adjacent possibilities and singleton assignments. Of 6889 initial
label/slot possibilities, 6769, 6755, 6754 remain for 37,38,39. Too weak
for recovery. No complete key search or compatibility claim.

Run lag_uniform.py. The checks include five planted rotation decks with the
same panel lengths and 312 generated forks with known 2- and 3-step returns
and distinct fork slots, K=3..41. Digests and head pairs in lag_uniform.json.
