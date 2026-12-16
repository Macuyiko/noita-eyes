# Input-selected front or back moves

Each input has a unique fixed read head, with a fixed
move of the selected card to front or back. Both endpoints
are excluded from read heads in this mixed model, giving
universal no doubles. For a repeated card, if previously
sent to front, its current rank is the count of intervening
distinct cards whose last move went to front. If sent to back,
its rank is 82 minus the analogous count for back. The
constraint is independent of any starting deck.

Use both framings, both gaps, full/trimmed N511 ties. One
12-second CP solve each. First verify the rank formula via
known mixed physical decks and fit one known-key full-shape
plant. A contradiction excludes the stated model conditional
on its ties. SAT is only repeat-level consistency. All data
exposed; no key fitting or language scoring.
