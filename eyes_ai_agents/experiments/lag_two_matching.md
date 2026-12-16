# What a two-step eye repeat reveals

Assume fixed distinct read slots H for K inputs, then a position permutation A or B
chosen by the input. Take the direction of a permutation to be old slot to new
slot. Assume A and B differ on exactly three slots D and every input moves the
card just emitted outside H. The entering deck can be arbitrary.

Let T(x) be the slot reached by the card emitted at x after the first update.
T(H) lies in the 83-K reserve slots. The two rows agree outside D. On D their
destinations are the same three slots E in a different cyclic order. T can lose
at most one distinct destination. Indeed each destination has at most two
possible sources and there are only three sources in D. Write c=K-|T(H)|.

Write e=|E intersect H|. If e=3, no slot of D may be readable, so c=0. Otherwise
e<=2 and c<=1. In either case c+e<=3.

Exactly K-e slots outside D lead to H, regardless of which row is selected.
Every such slot must be in reserve because a readable one would violate the
guard. Thus at least (K-c)+(K-e)-(83-K) >= 3K-86 of them lie in T(H).
For each of those slots choose one input x reaching it and call its common
destination y. Both x and y are distinct across the chosen pairs.

For any middle input, after reading x the ciphertext repeats two steps later
if and only if the third input is y. Conversely, if the same ordered pair
sometimes repeats and sometimes does not, the first landing is in D and the
last input lies in E. Only three distinct last inputs can show such ambiguity.

For K=33,35,37,39,41 the stored examples attain the bound. Split K readable
slots between three paths, alternating read and reserve starting with read and
ending with reserve. Insert 83-2K additional reserve slots in separate internal
gaps. The last reserve in each path chooses one of the other two paths by class.
Both classes exist. Hence exactly K-3-(83-2K) first inputs have a single readable
two-step destination independent of the middle class. This construction checks
the bound without requiring the example to fit the Eyes.

## Exposed corpus checks

Use raw[1,end) from all nine panels, zero-based header inclusive. Five events
start at W2[21], E3[27], W3[26], W3[76], W3[94]. The signature check alone
only requires that identical three-input words have identical repeat status,
which holds even without the three-position or no-double restrictions.

Run lag_two_matching.py for witnesses, matching and small deck checks.
Run lag_two_signature.py and lag_two_replication.py for common shifts of the
five events, retaining starts at body index 10 or later. Each draw uses nine
source excerpts altered to have exactly the ciphertext prefix tree. Positions
are shifted together for each of the 38 tests, using the same sample.
The three count columns give signature passes, then the three-destination
test, then a relaxed preimage capacity test. The larger run uses a fresh RNG
seed on the same sources. Neither run is a language identification procedure.
Generic phrases may be altered and unobserved inputs can fill unused slots.
