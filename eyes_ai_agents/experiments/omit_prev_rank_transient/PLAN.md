# One-cell slot startup transients in OMIT_PREV

Reuse N1212's native arbitrary-deck model for W1/E2, common raw-1
reset, rank-zero trigger, K=37 and both complete H5 and W1S rank
equalities. Allow the first physical read slot in either passage to
differ. Every subsequent aligned position must still read the same slot.
Drop only each first cell's slot-map edge. Keep the ciphertext cells,
trigger schedule, full-body domains and literal rank verification.
Expand the component storage to 83 labels because dropping edges can
split components.

Use two fixed-rule arbitrary-deck controls with an actual first-slot
disagreement followed by alignment in at least one passage. Select from
fixed seed ranges, and verify the exact physical truth before solving.
Test both controls under the relaxed model. Include the older same-slot
mode for comparison, with the same time limit. Require a replayable
positive for each control before evaluating the Eyes.

Test the eight listed N1212 trigger recipes at strides one and 37,
deduplicating the original commuting or duplicate recipe conditions.
Give each native rule 45 seconds and 200 million nodes, with up to
12 native workers across rules, and a bounded job timeout. Record all
verdicts and any exact prefix replay. A NO concerns the tested model
and at most one misaligned first slot per passage. Larger startup
transients, other rules and equality policies remain open. All Eyes
data has already been exposed.
