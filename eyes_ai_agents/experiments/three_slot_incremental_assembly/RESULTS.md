# E2 position 106 and a replay to the end of the panel

All six N998 charts left card 54 in a tail of an actor already used
by the end of raw 105. Reassigning unused labels or permuting idle slots
cannot move that bound card into an emitting head. Two newly fitted
charts now replay raw[22:118), all 96 cells, under all 30 H1 ties.
Both use 22 different input codes in the 35-cell period. warm_22.json
uses 29 codes in the whole excerpt, rev_22.json uses 28. At raw 106
the former emits 54 from slot 21, the latter from slot 51. Independent
forward decoding and backward decoding reproduce the keys and words.
One route grew disjoint components on the 92-cell suffix and extended
backward. The other searched the entire 96-cell interval in reverse.
Each fit has its own entry deck. The words are fitted input codes.

grow.cpp constructs each actor on first use. Its head and tail may
each occupy a fresh slot or an unowned boundary of an already active
component. Its attachment may meet another component or a fresh slot.
Each completed cluster here has one boundary and connects to the full
chart through an idle actor or the spare. The search prioritizes smaller
local charts. The first gate used the same 300,000 accepted-node limit,
five local actors and up to three position groups as N998. The 65-cell
blind planted control passed; the target now fit [41:107). This gate
left [3:118) open. Later fitting on the exposed corpus added subsets
of four to six groups around uncovered groups, up to 600 per round,
150,000 accepted nodes each and seven local actors. pool.py runs native
jobs on up to twelve CPUs and uses CP-SAT with 16 workers for covers.
Reverse fitting exchanges heads and tails. Separate warm starts allow
new prefix actors to join known suffix component boundaries. All attempts
and scope changes were exploratory. The candidate pools are incomplete.

The full 115-cell body did not fit the generated forward or reverse
pools. Neither 96-cell witness supplies the missing raw[3:22).
This is a compatibility result on previously exposed ciphertext,
with no predictive language or historical-key claim. Coordinates are
zero-based, header-inclusive, half-open; all 1,036 corpus cells loaded.
audit.json pins corpus, code and actual results. Logs contain cover
search diagnostics. Native component budgets precede each cover search.
