# Adding a fixed rearrangement to each wheel update

Separate arbitrary departure and arrival orders remove the
forced-coordinate contradiction in all 192 tested cases.
This includes shared or separate input steps, both N577 entry
conventions, all single-eye triggers from N588 for each policy
and all N578 Caboose gap pairs. This screen does not recover
any of the four required permutations.

If the departure order is a scalar multiple of the arrival
order, the result is sharper. All 336 cases with repeat-only
Caboose and all 336 with full Caboose at gaps 11/11 are
excluded. Each block covers four triggers, every common
nonzero multiplier and both mixed-sign multiplier pairs.
Allowing separate steps by bank and enforcing unique input
decoding was already included in the exclusion.

With only the four N577 windows, three of 336 compact cases
remain unresolved. They are trigger 11 with slopes (1,1)
and trigger 30 with (1,1) or (1,-1). No other independent
slope pair was tested, and full Caboose gaps other than
11/11 were not tested in the scalar subtest.

The sparse audit checked 1005 exclusions, including every
cross-bank implication used in the certificates. Known
reversible plants and a forced-collision test passed.
All 1036 corpus cells were loaded and all windows were
previously exposed. Both receipts contain input and code hashes.
