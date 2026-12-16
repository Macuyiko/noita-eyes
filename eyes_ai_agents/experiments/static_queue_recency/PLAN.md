# Static independent move-to-front queues

Model: partition83 eye-labeled cards into any number of fixed lists. An
input identifies one list and a position in that list, emits that card,
and moves it to the front of its own list. Each list may equivalently use
its other endpoint by reversing its coordinate convention. Input updates
are reversible fixed permutations, and repeated input words guarantee
isomorphism. Initial orders may differ between panels, but the partition
of eye labels among lists is shared. No cap on number of inputs or lists.

Equal input slots must select eyes from the same list. The three corrected
trimmed long-window hypotheses force a large connected component into one
list B. Enumerate every way to include or omit each remaining connected
component in B. For a repeated eye, its local front rank is the number of
distinct B eyes since its immediately preceding appearance. If two tied
cells both repeat and both eyes are in the forced component, equal input
requires equal such counts. Reject a B membership on any unequal count.
If all are rejected, exclude this static-list conjunction at ANY number of
lists, not merely two. Surviving B membership is necessary only, not full
list/order/rank compatibility. No changes to earlier insertion results.

Evaluate raw payload offsets0,1,2 separately, all with the three corrected
long-window equalities; separately add the corrected stutter. Budget: at
most2^18 memberships per case, exact enumeration; larger systems UNKNOWN.
Record one exact rank-difference witness per rejected membership and all
survivors. Use only core-component aligned outputs so every tested equation
is unconditional once B contains that component. Other constraints remain
unused, conservatively.

Controls: eight fresh physical sources on target panel lengths, alternating
two and three nonempty static lists and copied input words at the four
corrected windows. True partition and direct local ranks must satisfy all
necessary equations. Run the same finite membership budget on controls;
an UNKNOWN control is not a false rejection. Independent checker rebuilds
raw maps, components and recency sets and checks every enumerated rejection
or retained assignment. This is an exact necessary test, no optimization
or significance; no language, initial-key search or prediction is claimed.

Full1036 cells of data/corpus.json, all previously exposed. Raw coordinates
zero-based/header-inclusive/half-open. Payload offsets explicitly converted;
no heldout split for this necessary-condition test. Exact input/key/code
hashes retained in results.
