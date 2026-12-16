# A universal no-double test via state transport

In the N604 regular action, each input has a head eye
emitted from a reference source state and a tail eye
seen just before a reference destination state. At
any one state a universal no-adjacent-doubles rule
requires the sets of possible heads and tails to be
disjoint. Every input is available at every state.
Transport observed previous and next eyes to common
state occurrences along the N606 partial maps, and
check for intersection. Exclude a policy only with a
replayed cross-role match. Also measure lower bounds
on the two set sizes. Do not use raw 0 or raw 1 as
an observed body tail.

Test both entry and reset conventions, all Caboose
policies and gap pairs, with the same 20000 lifted
states per source cap. No refitting or new input ties.
Use a regular cyclic plant with disjoint heads/tails
and a negative whose recorded paths have no doubles
but whose transported head and tail coincide.
All target inputs and alignments were previously exposed.

## Preceding input comparisons

At each pair of linked states, compare the observed body
eyes immediately preceding those states. A transported
mismatch forces different preceding inputs, even without
reverse unique decoding. A match forces equal preceding
inputs only if the previous input is uniquely decodable
from the destination state and preceding eye. Record both
kinds, excluding already tied positions. Separately retain
the raw witness for two different tails at one state,
which rules out a common post-emission eye. Use the same
paths and cap; no new equality assumptions or refit.
