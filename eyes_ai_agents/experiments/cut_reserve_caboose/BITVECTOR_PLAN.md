# Compact whole-state Caboose recovery

Keep N564's two continuous spans, separate arbitrary entry decks,
one fixed class map, and the four equal copies of the 24-head
word. Test the two gaps separately with the same plants.
Use seven-bit position variables, an aliased head variable for
each tied read, and one shared movement bit per head variable.
Trace all observed cards from reset through their last use.
Initial slots are injective. The last move into a live read
slot reduces to the cut alone because reversal leaves live
slots unchanged.

Run QF_BV with a 20-second timeout per original plant, global
label renaming, and admitted target. A verified recovery of
either label variant admits that gap's target. Validate the
single-step representation on all literal card slots and
include an adjacent-double negative. Verify returned keys by
forward replay. Freeze them before checking outside the spans.
All corpus cells were exposed. UNKNOWN excludes nothing.
