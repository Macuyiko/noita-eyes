# N919 joint window feasibility from both ends of an interior deck

Same 83-card D33 right S8 body K41 model as N918. Each case seeks one
deck for an entire selected interval. Compare forward, reverse and
center-out origin search with equal 100,000-node caps per arm per interval.
All three arms run on all cases and share the same mechanics. Keep all
cap outcomes. A complete search with no witness may signal exclusion only
after independent certification. A witness proves feasibility of its interval.

Load full 1,036-cell target and both full N913 known-key controls.
For each panel and each width 16, 24, and 32, choose the body interval
with the most repeated cells, earliest tie. Include the entire body as a
fourth interval. This is retrospective selection and uses the same rule
for both controls and target. No assumed letters or inter-panel ties.

For the center-out arm choose the expansion order by trying every cut.
For each cut start with no assigned labels. At each step extend to the
next left or right ciphertext cell. Prefer a previously seen label, then
one with the closest other occurrence in the remaining word, then the left
side. Choose the cut with the fewest fresh labels needed to reach its
first eight repeated cells (or all repeats if fewer), earliest tie.
This order is fixed by ciphertext. It does not use known control keys.
The two branches evolve from one arbitrary shared interior deck. Identity
origin numbering at the cut is label symmetry. Both branches share the
same assignment from visible labels to origins.

Independently check all returned decks by full physical interval replay.
Exhaustively compare all n5 equality patterns up to length 6 with direct
legal-head enumeration, including infeasible patterns and end cuts.
Validate all control words against the whole planted keys. Falsifiers are
an invalid witness, an exhausted positive, or an oracle disagreement.
Measure each arm's witness count and complete results, with the 27 short
intervals and nine whole bodies distinguished. No extension of these caps
after evaluation. 180-second between-interval guard per dataset and arm.
Record actual corpus, controls, known keys, scripts, and witness hashes.
All target data were exposed. Raw zero-based header-inclusive half-open
coordinates. Whole-body witnesses would still leave shared reset unresolved.
