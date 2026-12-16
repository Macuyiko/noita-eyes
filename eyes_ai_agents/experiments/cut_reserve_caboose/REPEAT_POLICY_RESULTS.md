# Repeat-participating ties still reject the retained sparse bridges

Keep only the ten offsets that participate in a repeated pair
in the N575 four-copy pattern. The two W1 gaps may vary
independently, but all four gap pairs map those offsets to the
same raw coordinates. Their physical constraints are identical.

Across the 12 retained observable internal schedules and all
bridges with at most five reversals per panel, the card-domain
and tied-head screen retains 256 distinct schedules after
restoring the original terminal bits. Every one is infeasible
in the full post-fork model. The original first 12 trials were
expanded to all 256 after the gap-label equivalence was checked.
The known-move literal control recovered a key.

An independent Boolean solver reproduces all 256 exclusions
using only the fixed spans. An independent literal matching
check already rejects 46 at raw slot matching, 14 at single-card
class consistency, 14 at tied head propagation, and 154 at
matching after that propagation. The remaining 28 require
stronger joint constraints. In the Boolean diagnostic, freeing
classes admits 56 prefix fits, permitting shared card slots
admits 30, and dropping the ties admits 122 with 12 capped.
Those are separate relaxations, not alternative decipherments.

The result excludes this retained schedule inventory with a
common fork and the sparse bridge bound even when every
singleton equality is dropped. The internal schedules were
originally selected using the stronger word policy. Other
schedules or denser bridges can still support the weaker policy.

The 1,036-cell corpus was exposed. Raw positions are zero-based,
header-inclusive and half-open. Input and key hashes accompany
the outputs. No plaintext was recovered.
