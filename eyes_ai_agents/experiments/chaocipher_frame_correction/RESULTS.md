# Corrected two-deck frame and read coverage

N544 tracked the left insertion arc as if the two decks
had the same post-read origin. The right deck rotates one
extra step. Its active cards can be fixed in a common
absolute coordinate frame only by restoring both arrays
to that frame, which changes the left transport. The
original five-to-seven unread-card claim is invalid.
Literal two-deck witnesses now read every one of those
originally named cards in all nine capped cases.

The corrected exclusion uses different slots. For a
selected read at r, a left card at relative offset u in
2..41 slides to u-1 during insertion. Restoring the
right origin puts it back at absolute slot r+u. Thus
those positions are fixed under this move. In each of
the nine arrangements, the active sites are (0,2,d,d+2).
Every slot from d+4 through 41 lies at offset 2..41
from all four read sites. The intersection contains
four to six pointwise fixed cards, none at a read site.

Literal two-deck reachability and a separate arithmetic
audit agree for the nine cases. Across 66 safe quadruples,
28 have at least one unreadable initial card under the
corrected transport. The other 38 can reach each card
individually. This is not a simultaneous replay witness.

Since the panel bodies collectively use all 83 eyes,
the corrected invariant still excludes all nine capped
cases with a shared reset. Combined slots 27 through 81
remain excluded with the specified update and universal
no doubles. Separate panel resets remain outside the
coverage argument. The corpus was fully exposed.
