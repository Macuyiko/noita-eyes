# Plaintext-triggered read switch

All 32 branches admit gate histories under the full139 equality policy,
including the refinement with a common initial bit, all selected groups
toggling, and other named groups holding the bit. The independent checker
replayed 64 histories and checked the input hashes. The 32 branches are the
four minimum switch covers times eight partitions into one or two triggering
symbols, up to renaming.

In every cover, the forced toggles before E4 raw 51 and E5 raw 52 have even
combined parity. A common start and opposite bits at those coordinates
therefore require an odd number of toggles among the 44 unassigned prefix
cells. At least one of those cells must decode to a triggering symbol in
this refinement. This is a necessary condition under the model, independent
of the solver's choice of bit history. The partition into one or two symbols
does not change it, since both symbols toggle the same bit.

This check fits the exposed full corpus and tests a relaxation. It leaves
unassigned symbols free and imposes neither a shared physical deck update
nor an injective read table. No prediction split or physical key was tested.
Positions are zero-based and header-inclusive. Raw 0 is external, and the
stored bit is the state before the read at the given coordinate. The state
at raw row length is the final state. Input and program hashes are in
result.json.
