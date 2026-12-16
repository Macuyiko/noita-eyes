# First-appearance certificate

Before a card's first emission its slot cannot have changed in any
model that permutes only already emitted cards after each read.
Distinct first emissions therefore require distinct original slots
if they occur in one panel, or across panels with a common deck.
This invariant is independent of which emitted cards are moved and
how they are permuted.

All 375 tested lagged shuffle rules fail all three fixed-head
policies and all 32 toggle-27 switch branches. The same certificate
rejects every case. E1 raw 2 emits 5 for the first time and E3 raw 77
emits 64 for the first time. The equality group requires one read
slot. A separate encoder reconstructed the corpus from the inferred
slot sequences for every lag rule before checking the equalities.

Even allowing different initial decks and a phase-controlled slot
for every symbol fails for arbitrary emitted-only permutations with
the fixed 27 toggle. Within E3, raw 2 and raw 77 are in the same
equality group, each is a distinct first emission, and neither
follows a 27. They would have to share one phase-zero slot. Twelve
groups per policy contain a same-panel same-phase conflict. With a
common deck, the three policies each have 64 first-emission groups
requiring more than one slot, and at least one group needs five
different slots regardless of the gate. These are conditional on the
stated equality policies, read-before-update, and external raw 0.
A shuffle that moves unseen cards can evade this invariant.

All 1036 cells were loaded with zero-based raw coordinates. All
inputs were exposed. This is an exact family exclusion and supplies
no recovered key. Hashes and per-case witnesses are in result.json.
