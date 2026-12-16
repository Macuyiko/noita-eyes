# Two-eye hidden routing with at most 37 heads

The 46-hidden-slot decision reached UNKNOWN at 120.08 seconds
in Z3 5.3.3. It produced no key and does not exclude a lookup
on both complete eyes. The instance used 844 observed contexts,
839 after forced equalities, and 1812 assertions.

The model does not track every card position. Each context
maps to the initial card label of its hidden destination.
A repeated emission requires an intervening selection of its
earlier destination. A card initially hidden requires that
destination to have been selected before its first emission
in each panel containing it. These two conditions suffice.
On a hidden-slot swap, a hidden card moves to an active
readable slot, and only its own emission can move it again.
Consequently each observed eye can be read from an available
slot if the two conditions hold. All 83 card labels occur
in the bodies, so 46 hidden slots leave at most 37 heads.

Exhaustive enumeration independently verifies the four-card
controls. There is a physical two-destination key and no
three-destination key for the toy. The checker also verified
input hashes and independently counted full-corpus contexts.

All 1036 exposed cells were loaded, raw 0 external, with
a distinct first-body context sentinel. There were no legacy
plaintext constraints and no prediction split. The proposed
post-fit alignment comparison was not reached. Source and
program hashes are in result.json.
