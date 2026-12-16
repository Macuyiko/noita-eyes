# Full-corpus decoder with multiple hidden partners

Use a common reset and ordinary fixed read heads, each swapping
with its bank's one hidden slot. A bank is a fixed set of initial
card labels. The per-bank subsequence must have no adjacent
repeat, and the hidden reset label must never be first in a
nonempty panel subsequence. These conditions suffice for a full
inverse with no assumed plaintext alignments or language.

Enumerate every bank of size two through four on all 83 labels.
For each label record a lower bound on its minimum bank size
(use five when no enumerated bank contains it). Sum reciprocals
to bound the number of possible banks from above. Construct a
witness by packing small banks and verifying the leftover as one
bank. Budget 128 deterministic seeded greedy packs, one complete
enumeration. Do not claim optimality from the greedy result.
Check a planted feasible bank and an adjacent-repeat negative.
Independently decode and encode every panel for the selected key.
All 1036 exposed, raw0 external, no prediction split.
