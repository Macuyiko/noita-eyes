# Physical swaps across the two Caboose gaps

Eleven of twelve local bridge cases have physical slot
assignments. Both gap placements allow two distinct inserted
symbols whose swaps share a hidden partner or use two partners.
The late placement also allows two reads of the same inserted
symbol. The early placement allows that only without the
legacy tie W1 raw 51 = E2 raw 56.

The early gap begins at W1 raw 51 and its first matched
post-gap read is raw 53. Both would use the head of E2 raw
56 if the legacy tie holds. Reading one symbol twice applies
its involution twice, so the deck returns to its entry state.
The same slot at raw 51 and raw 53 would then emit the same
card, contrary to the corpus. This proof applies to any fixed
involutive update for the repeated symbol, not only one swap.

The local SAT results use arbitrary independent decks at
the gap entry. They enforce the pre- and post-gap relative
maps, the two shared W1 moves and both actual inserted reads.
The checker completes each partial deck to 83 cards and
replays those moves. The surrounding shared words are
represented by relative-map constraints only. The witnesses
do not supply a shared full-panel key or prove that either
gap is an insertion in plaintext.

All 1036 cells were exposed, raw 0 external, zero-based raw
coordinates, no prediction split. Input and code hashes are
in result.json.
