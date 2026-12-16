# Full Caboose word under fixed-head hidden-partner swaps

Treat the four 24-column Caboose copies as one shared input word
with two additional shared W1 inputs at one of the N472 boundaries.
Use fixed heads, one hidden partner per head, and independent
starting decks. Every update exchanges its read head and partner,
so the emitted card is automatically unavailable at the next read.
The gap inputs may be the same or distinct with a common or distinct
partner, with and without the N474 legacy tie.

For each emission, find the last use of its head. If that use has
a preceding use of its partner, the card emitted now must be the
one emitted at that preceding partner use. Otherwise it is a first
appearance. Enforce the observed most recent ciphertext occurrence
using these chronological relations. No plaintext alphabet cap below
the number of represented heads. Check capacity against 83 slots.

Run twelve cases with five solver seconds each and a planted
positive and negative control. For SAT, infer entry deck slots
from a token simulation and physically replay all four words.
On UNSAT preserve the exact model scope. All 1036 exposed cells
loaded, raw0 external. No historical prediction or full-panel key.
