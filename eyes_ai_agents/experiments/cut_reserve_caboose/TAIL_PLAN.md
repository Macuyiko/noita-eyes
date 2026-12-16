# Exact extension of the common six-reversal schedule

Freeze the common six-reversal schedule found by the sparse
test, including the tied classes at its final reads. Allow
the actual entry decks and class map to be refitted. Extend
both tails one cell at a time, saturating W1 at its full
length, until the first impossible depth or the two tails
are complete. Allow at most two additional reversals before
the final reads, with the new terminal bits free.

Exhaust every such extension schedule at every admitted
depth for both gaps. Check literal replay and freeze the
first compatible key at the deepest successful depth before
measuring continuation. This is a retrospective compatibility
test of the selected move chronology. No solver timeouts.
