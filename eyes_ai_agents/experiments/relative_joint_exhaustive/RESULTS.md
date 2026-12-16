# Exact early-plus-late exclusion for equal step-ratio codes

**No rank chart modulo 83 can give identical step-ratio codes to the four
early copies, attain the one-disagreement E1/W1 stutter, and also give
identical codes to any one of the four tested late comparisons.** This
closes the extension question left open by N1149's sample of 39 charts.
It assumes equal latent codes in the stated windows. Homophonic plaintext
can agree despite the forced latent-code differences.

The four early copies are W1[34:57), W1[64:87), E2[39:62), and E2[74:97).
Identical step-ratio codes within them imply a scalar affine map between
the ranks of their full slices. Attaining the one-disagreement stutter
requires a fourth affine map on E1/W1[34:38). Its shared label 14 and
initial label 51 normalize to ranks 0 and 1. The chain
51 → 26 → 20 rules out stutter multipliers 1 and −1. Each of the first
three maps can have any of 82 nonzero multipliers.

| Census | Count |
|---|---:|
| All normalized multiplier tuples | 44,109,440 |
| Inconsistent primary shift systems | 1,050,091 |
| Consistent rank-deficient primary shift systems | 6,308 |
| Full-rank primary shift systems | 43,053,041 |
| Shift assignments checked, including every free value | 43,576,605 |
| Distinct injective 47-label cores | 166 |
| Cores admitting disjoint placements of both other early components | 52 |
| Total placements on the 58 labels touched by the early maps | 144 |

The other two early components have seven and four labels. The 144
placements count before arbitrary filling of the 25 labels absent
from the early maps. Every valid early chart therefore projects into
the 166-core set. All 39 stored N1149 witnesses reappear in that census.

| Late comparison | Correspondences with both labels in the early core | Early cores that extend |
|---|---:|---:|
| E4[68:98) / W4[71:101) | 10 | 0 |
| E4[68:98) / E5[69:99) | 10 | 0 |
| W4[71:101) / E5[69:99) | 9 | 0 |
| W4[34:67) / E5[33:66) | 9 | 0 |

Every late map fails using the 47 fixed ranks alone. Two distinct
correspondences determine its slope and intercept, and at least one
other pinned correspondence contradicts it. Changing any of the other
36 ranks cannot fix the failure. Under the early hypotheses each late
triangle pair must have at least one latent-code disagreement. The
separate W4/E5 flank also needs a disagreement. Within the triangle
at least two scored cells must differ from their column's modal code:
a single exceptional cell would leave the other two copies identical
throughout. The flank and triangle use disjoint cells.

The independent audit reran the full enumeration from separately
constructed trees seeded at ranks 0, 1, s and s², and solved the shifts
in reverse column order. It matched all 80 per-multiplier census rows,
all 166 cores and all placement counts. The late test was replayed by
cross multiplication. It retained 498 synthetic affine maps on those
cores and rejected 498 corresponding two-image swaps.

The full 1,036-symbol corpus was loaded. The late comparisons were
outside the early-core generation and were already exposed.
Coordinates are zero-based, header-inclusive and half-open. The
JSON receipts pin corpus, code, prior witness inputs and core hashes.
The exclusion is scoped to step-ratio feedback modulo 83 and the
listed equal-code assumptions. Projective feedback and models that
permit additional early disagreements remain open.
