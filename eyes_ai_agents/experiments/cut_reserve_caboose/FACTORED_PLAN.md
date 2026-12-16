# Factored backward origins for the Caboose copies

Use the same full continuous two-panel model, gaps and plants.
Trace each emitted card backward to its entry slot. Memoize
backward steps with identical incoming expressions and class
bits across copies and panels. Equal labels must end at the
same origin, and distinct labels at distinct origins. This is
an exact reset-deck construction, not a short projection.

Use 25 seconds per case, one Z3 QF_BV solve with fixed seed.
Test the original and renamed controls for each gap and the
adjacent-double negative. Only solve a corpus gap if a literal
control key is recovered. Check all inverse slot moves with
literal decks. Independently replay and freeze any target key.
All corpus cells were exposed and UNKNOWN excludes nothing.
