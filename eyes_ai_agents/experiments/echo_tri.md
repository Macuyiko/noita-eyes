# N2207. Does a short return locate a third copy?

All nine exposed panels, raw zero-based header-inclusive. W2[35,60,66] (individual positions) all 62, W3[51,76,82] all 37, E4[20,45,51] all 47. The 32-cell windows disagree in equality pattern. At offsets 21,25 only W2 matches and at offsets 25,27 only W3 matches. No single repeated input passage under a perfectly isomorphic cipher.

Exploratory scan after noticing these distances. Count distinct panels containing a triple of equal values with one successive distance 1..10 and the other >10, in either order, total at most 40. Retain all within-panel equality/non-equality comparisons at distances <=10, freeze endpoints of those equalities and the explicit opening and passage ranges listed in the script. E4's triple is frozen. Preserve each panel histogram. Reversible symmetric transpositions, six attempts per movable position per panel to a common intermediate state and the same budget from there to each of 2000 controls. Second sensitivity run additionally rejects cross-26-cell-block swaps. Not a model of language. Brute force triple enumeration agrees on target, intermediate and planted nine copies.

| Controls meeting or exceeding observed | Panel | Within block |
|---|---:|---:|
| Selected 25,6 reaches three panels | 4 | 22 |
| Any distances reach three panels (frozen triples included) | 2000 | 2000 |
| Any distances add two panels beyond frozen occurrences | 617 | 365 |
| Any distances with exactly one frozen panel add two | 54 | 45 |
| At least two correct calls across all distances | 78 | 45 |

For each recipient, two other panels must exhibit the triple. From each matching short pair in the recipient infer the remote symbol. Only score movable locations and require one unambiguous proposed symbol. Eligibility depends on prior exposure including short comparisons. Ten calls, two hits, W2[35] and W3[51]. Both reuse the same triple family and each uses the other as donor. Zero other hits. These are exploratory conditional reconstructions, not independent forecasts. No justification to add plaintext ties or infer a period.

Run python -B experiments/echo_tri.py with and without --rows. JSON files store hashes, positions, calls and sample vectors ordered as call count, hits, then first four rows above.
