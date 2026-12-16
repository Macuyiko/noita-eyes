# Consistent slot for the emitted label immediately after every trigger

Keep the N1160 reset relaxation, but require every trigger to carry
its emitted head-zero label to one common landing slot d. This is
necessary for a fixed permutation because d is its inverse image of
zero. Allow the rest of the post-trigger deck to vary freely. Inspect
the full bodies of all nine panels and the two proposed shared-shape
openings. Use widths 27 and 37 and every structurally safe normal
stride. The landing slot ranges over the slots outside the read
window. Use no guessed words, trigger locations or language.

For every segment compute the exact set of supported landing slots
of the preceding emitted label. Start from one slot matching and
compute support by alternating paths. Run the segment dynamic program
with a bitmask of landing values, requiring the same value on every
segment. Intersect the domains across all nine panels and across the
two proposed paired shapes. Panel schedules and initial decks are
independent in this relaxation; survival gives a necessary
parameter combination, not a common-key witness.

Check the exact support algorithm against brute force on small decks.
Verify all segment and panel conclusions with a separate matching and
reachability implementation, and explicitly force each candidate slot
on a fixed stratified sample of segments. Two full N1155 controls must
retain the true landing and every planted first-to-last trigger segment.
