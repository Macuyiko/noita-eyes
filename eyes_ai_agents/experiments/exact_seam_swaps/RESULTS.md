# N426. Exact seam exclusion for two swaps

The relative map after the one-read gap is the before map
composed with the two gap updates in E4 pre-gap card
coordinates. Since the updates are involutions, the E4
shuffle acts first and the E5 shuffle second on a source
card before the before-map lookup. The previous outputs fix
the hidden card pair. Each gap output identifies the card
on that side's read slot. The E5 read slot in E4 coordinates
is unknown and solved jointly with the optional transpositions.

All four optional-swap flag combinations are UNSAT for P4,
P4_data and the retained seam. A second encoding eliminates
the relative map entirely, imposing pairwise equivalence of
source equality and target equality with bounded integer
slot variables. It confirms UNSAT for the union of all four
flags in each repair. A planted case admits its extra swap
and rejects the one-swap restriction.

Thus with fixed heads, one common hidden slot and self-inverse
shuffles, at least one of the two gap updates must use three
or more disjoint swaps if P4 or the retained seam is correct.
Arbitrary panel starts are allowed. P4_data already contradicts
a common destination without a swap budget. The exclusion
does not extend to different destinations, noninvolutions or
other equality hypotheses. Full 1036 exposed cells, raw zero
external. No key or plaintext recovered.
