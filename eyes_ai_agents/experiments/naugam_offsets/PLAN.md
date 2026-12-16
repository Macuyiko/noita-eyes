# Naugam offset screen by repeat-card reachability

Literal recipe from the supplied community discussion:
read head i in [0,K), swap positions i and i+D, then
rotate right by S, on an 83-slot ring. Fixed D,S,K and
one copy of each card. Analyze the universal no-double
branch: the translated window by D+S must be disjoint
from the read window. Enumerate all 83^2 offsets, at
the largest allowed K for each. A smaller K is a
restriction and cannot repair a contradiction.

Between consecutive emissions of a card, its position
may move by the fixed rotation or by the partner-side
swap and rotation. It may never move by a read-side
swap in the interior, which would emit it. Compute
exact single-card reachability from one emission head
to the next, allowing independent choices for different
cards. Impose arc consistency on these necessary
relations across every corpus repeat. Use three policies:
no equality ties, and all Caboose head ties under each
gap, including the two skipped W1 pairs. Test first
cell included and external. Allow independent resets.
A nonempty arc-consistent network remains unresolved.

Fixed budget all offsets, six cases each, no timeouts
or selection by observed results. Positive recovery
check: preserve all planted true heads under the
literal physical recipe. Compare every single-card
transition against exhaustive tiny-deck input words.
No statistical null needed for a necessary implication.
All 1036 previously exposed, no blind holdout.
Coordinates zero-based, header-inclusive, half-open.
