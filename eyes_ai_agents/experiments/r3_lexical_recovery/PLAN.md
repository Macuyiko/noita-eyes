# Word-guided R3 recovery with a supplied head alphabet

Use the English Gutenberg Grimm vocabulary cached in the workspace.
Use head zero for the separator and heads 1–26 for a–z in alphabetic
order. Each training panel starts at a word boundary and can end midword.
Treat this as an explicit additional model, not a claim about the Eyes.

Generate two full-shape plants from complete words in the supplied
vocabulary, with shared opening words, equal-length substitutions in
two early pairs and one inserted character in a shared late passage.
Both use arbitrary common starting decks and a supplied fixed trigger.
One trigger is an arbitrary permutation and the other is Mongean.
No actual word choices or shape ties enter the solver. Train on seven
full panels, hold W4/E5 out. Recover the exact deck and both reserve
input tapes. Use a word trie to bind the root slot at each read,
rejecting inconsistent label/slot assignments. A completed word inserts
the separator at head zero and then applies the trigger. Branch on the
frontier with fewest compatible words, clipping only the order probe
and enumerating its full candidates when chosen. Cap at 100,000
expanded nodes or 75 seconds per plant.

Independently enumerate tiny deck/key sets, replay every result
physically, and check planted both exact and held-out decoding.
Only after both plants pass, test Mongean at stride 37 and inverse
shuffle at stride 31 on the actual Eyes with the same intentionally
narrow lexical assumptions. Use the
full nine-panel framing with raw 0 external, and do not use reserve
panels in fitting. Report capped searches as unresolved and any
recovered key as a fit until physical validation. No evidence of
actual language or alphabet order is assumed.
