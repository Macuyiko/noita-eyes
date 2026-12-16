# One-hub chronology for the complete E2 and W1 panels

Use a unique-card deck per panel, with arbitrary independent
resets. Each move selects a fixed head and swaps it with one
common hub, emitting the old head card. Test the two frozen
Caboose boundaries with all 24 aligned columns, both extra
W1 heads equal across the two W1 passages, and distinct or
identical from one another as separate cases. No legacy tie.
Evaluate raw0 included and external separately. Entry decks
must now account for the complete chronology of each panel.

For a repeat, the current head is the one used just after the
previous emission of that card, and cannot be used in between.
A first observed card may come from a previously used head
only if its only prior use was the first read, which deposits
the unseen hub card. Use the minimum equality closure and
independently verify by replaying symbolic initial cards, then
assigning them to visible card labels. A first/read conflict
gives a literal chain of required head equalities.

Test the same rules with the Caboose ties absent, and on four
independent entry segments to recover the earlier scope. Use
planted single-hub full panels and a planted false tie. If a
joint full-panel case fails, enumerate exact minimal repairs
by dropping entire normalized-column ties, including the two
gap-column ties, with conflict-driven branching. Cap at 50,000
subset checks per case. Repairs diagnose the hypothesis;
they do not establish plaintext. All 1036 previously exposed.
