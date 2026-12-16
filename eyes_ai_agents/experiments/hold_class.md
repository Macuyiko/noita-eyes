# N2246. One spare with arbitrary input-dependent rotation increments

All nine previously exposed panels in data/corpus.json. Raw zero-based,
header-inclusive, half-open. No holdout. The test is conditional on
uninterrupted identical inputs in the compared windows, with no language
or alphabet size assumption. Use a common starting deck and phase before
raw 0 or before raw 1. Independent phases with the same physical deck
would also preserve the necessary differences below.

The 82 active physical slots stay put. Input p selects (p + phase) mod 82,
emits that card and exchanges it with the hidden card. Phase increases
by any fixed function of p. Name slots after their initial occupants.
Given the initial spare, the ciphertext identifies each selected slot
by name. After c is emitted the old spare takes c's slot and c becomes
the new spare. No knowledge of the numerical placement is needed.

Within a repeated input passage the phase difference is constant, since
each matched step adds identical increments. The two traces of named
slots must therefore be related by one translation in a common placement.
In particular, two visits to a slot must correspond to two visits to a
single slot in the other passage. Full windows each fail this test.
For H6, W1[60] and W1[68] access one slot, whereas E2[70] and E2[78]
access distinct slots. All conflicts involve offset zero.

Delete exactly the first column of each window and compare any two
windows jointly. Assign independent differences x and y, even if they
might not be realizable. Each matched pair of tokens gives a directed
edge with the corresponding difference. Traverse edges, negating the
difference when going backwards. Reject conflicting coordinates for
one token or coincident coordinates for distinct tokens in a component.
Scaling by a unit modulo 82 normalizes x to 0,1,2 or 41 while y ranges
over all 82 residues. Disconnected components are not packed together.

The 74 legal raw0 starting spares and 82 raw1 spares each give zero
surviving difference pairs for nine of ten window pairs. Only H5+H6
survives (69 spares raw0, 82 raw1). No key inferred. With only scattered
equalities the intervening phase differences can change, so this test
cannot exclude the family under that policy.

Reproduce with python -B experiments/hold_class.py. The JSON includes
window coordinates, starting spares, counts of normalized pairs, corpus
and code hashes and ten key hashes. Ten generated checks use the same
test on two planted 32-input copies per window with different prefixes,
at nominal class counts 1,2,3,5,37 twice. They check preservation of
true equal passages, not blind recovery. This extends the fixed-shuffle
discussion of N1038 and seeded N1360/N1361 in this conditional setting.
