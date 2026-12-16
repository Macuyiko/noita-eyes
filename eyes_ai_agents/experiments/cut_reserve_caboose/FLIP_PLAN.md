# Minimum reversal events forced by repeated cards

For K=S=39, a repeated card must move from a live slot back
to a live slot across the exact observed gap. Enumerate all
binary reversal words for gaps 2–8 and retain only those
with a live-to-live trajectory. For longer gaps, require
one or more reversals only if the all-cut trajectory has no
live-window overlap. Otherwise leave that interval open.

Minimize reversal events for the two Caboose spans, with no
ties and with each gap's equalities on reversal bits. Also
test all nine raw[1:] bodies with no ties. This is a relaxation
with no class consistency, shared card assignments, or
plaintext inferred from a repeat. Verify the word tables by
literal card moves and the optimizer witnesses by replay.
Use one worker, ten seconds each, and retain bound and status
separately. All corpus cells were exposed.
