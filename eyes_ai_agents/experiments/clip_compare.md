# N2143. Does the seven-change fit depend on real cross-pair identities?

The target and fit recipe were previously exposed (N2141-42). This tests
specificity, with no prospective prediction. Same five turns and arbitrary
83-circle throughout. Header initially hidden, common reset, no alphabet
cap or distant ties. Raw zero based E1/W1 [1,50), E4/E5 [1,43).
Require equal origins within each pair after every read. This forces an
input difference at the start of every mismatch block. With seven total
there is no room for any other difference. As in the shared N2141 fit,
also impose zero turns before the first difference within each pair
and more than four cells after the final difference.

Keep E1/W1 intact. Permute E4/E5 together within pooled E4/E5 frequency
classes, fixing both their headers and the common 66,5. Reject changes
in any cross-pair literal equality at the same raw offset. Thus every
within-pair equality pattern and pooled label count survives. Off-offset
identities between the pairs may change. The 24 controls are distinct,
seed 2143. They test only this source of evidence, conditioning on the
stutter patterns themselves. Same 12-worker six-second CP-SAT fit on
each, including target. No retries. No optimization of input count.

Target SAT (56 indices). 17/24 controls SAT (53-67 indices), 3 UNKNOWN,
4 infeasible. In every rejection, 63 would require three distinct neighbors
since each differing output pair with equal input and origin must be adjacent.
All successful keys replayed. The ability to fit seven is common under
these controls. This does not compare the exact minima of the controls.

## A conditional plaintext constraint

For either pair, take a differing output with equal input h. At the common
origin the two physical offsets are h and h+1. If the next equal input
again gives different outputs, either those same cards appear reversed,
or the adjacent offsets straddled the cut after the turn. Only the latter
works here, since the next pair is disjoint. Thus S[h]=h+1. Conversely
that turn leaves the hidden offsets at 82 and 0, guaranteeing different
outputs for any next equal input.

In each three-cell mismatch tail [26,29), [34,37) in E1/W1 and [22,25)
in E4/E5 the first two turns must therefore both be of this form. After
the first turn the first pair occupies offsets 82 and 0. The second pair
cannot use h=0 or 81 since that would reuse a card. Of the four possible
h with S[h]=h+1 this leaves only 15 or 66. Consequently raw 27 and 35
in E1 and W1, and 23 in E4 and E5, represent at most two input symbols.
This also holds for every fitted control. Unequal origins or extra edits
can evade it. It is not a recovered plaintext or an identified letter.

Run python -B experiments/clip_compare_check.py for deterministic replay
of clip_compare.json. Run clip_compare.py with ortools to refit (replaces
the JSON, parallel time-limited results can vary).
