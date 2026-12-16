# N2153. Crossing the two repeat paths at card 13

Raw zero-based E2[25,98) and W1[25,90), all data exposed. Fix only
the two permutation rows and each N2152 class schedule on E2[35,98)
and W1[30,90). Enumerate all 1024 x 32 preceding binary words. Require
the same arbitrary deck at raw 25. This follows from shared raw 1 by
deterministic decoding of the identical [1,25), or shared raw 0 when
the two initial inputs select the same shuffle. It need not follow from
different first shuffles. Nothing is assumed about earlier deck contents.

## No input ties, original 37 slots with original classes

For each label intersect possible entry slots over every occurrence.
There are 27 common labels including the bridges. Every word pair leaves
at least 2 (trial 136) or 3 (trial 154) common labels with empty domains.
The search checks matching if domains are nonempty. Relaxing the selector
classes independently at each read permits a matching very quickly.
One planted positive per trial generated with the same rows and schedules.

## Arbitrary readable subset of 83, fixed class per slot, universal no doubles

Restore the 47 E2/W1 weak input ties. Start with separate entries at 35
and 30. Within each panel a repeated card ties two head positions by
the product of the intervening moves. Equal inputs tie positions directly.
For each connected component try all 83 positions for one read and
propagate. Check all cycles and label injectivity. Before imposing even
class consistency or no doubles, the B and D components of N2151 have
one realization each. E2[46] is B and W1[46] is the middle gap, but
W1[46] also equals W1[74] in ciphertext, a D read. Consequently both
positions of card 13 at the private entries are fixed. Tracing them to
raw 25 leaves 434 and 388 word pairs respectively.

With within-component guard and class checks, intersecting domains for
13,26,64 leaves 352 and 321. Now merge all occurrences of each card
across both panels from raw 25. Each equality induces a bijection on
entry slots. Enumerate one slot per component and reject empty components
or conflicting unique assignments. All remaining cases fail. 32 generated
shared decks per trial pass the joint test with the true bridge words.
No negative inference from mere failure to construct a key.

Only two fixed schedule pairs excluded. The same row pair with different
schedules is open. The repeated use of the same exposed data makes these
counts filter sizes, not likelihoods.

Run python -B experiments/gap_root.py and python -B experiments/gap_cross.py.
Companion JSON files record hashes, controls, counts and assumptions.
