# Compact alternating rank rules without passage equalities

The smallest shared input alphabet in this atlas is **80 codes** with
raw 0 as the primer and **79 codes** with raw 0 external and raw 1 as
the primer. The search assumes the cipher guarantees no doubles.
It imposes no plaintext equality, crib or language score.

Each phase uses input A(next eye) minus r times B(previous eye) modulo
83, with r nonzero. The rank charts are numeric, reciprocal with any
pole, or lexicographic orders of the three quinary digits with any axis
priority and a common permutation of the five digit values. A pole
maps to zero. Independent affine normalizations of the two charts
leave 443 distinct orders. The multiplier absorbs their relative
scale. A final affine change of the input code separately in each
phase is allowed in the shared-alphabet calculation.

A code can cause an immediate double if it equals A(x) minus r B(x)
for any eye x. Every code used in the corpus must be available in both
phases, so neither phase can use such a code. The first scan tests all
16,092,418 ordered chart and multiplier choices with private panel
phases. Only the 443 normalized same-chart choices with multiplier 1
survive in both Eyes framings. Every one of these choices passes the
structural check. The exact minimum width for the first phase alone is
78. The independently relabeled control behaves similarly.

For the joint minimum, the nine private phases have 256 assignments
after fixing E1's phase label. For each assignment and each chart, find
the unused code set in each phase. The unused set for both phases is
their intersection after adjusting the second phase's codes by an
arbitrary affine map. The intersection must contain both phases'
forbidden codes. Independent verification compares affine equivalence
classes of unused subsets containing their local zero and replays the
attaining keys forward and backward on every observed transition.

| Input framing | Eyes minimum | Matched label-renaming minimum |
|---|---:|---:|
| Raw 0 primer | 80 | 80 |
| Raw 0 external | 79 | 80 |

Two planted 37-code controls with the complete nine-panel shape recover
their exact first-phase rules, offsets and palettes from the first two
thirds of each panel. Frozen rules decode 175/175 and 174/174 reserved
first-phase codes. One planted rule has distinct source and destination
charts. The joint minima use all the previously exposed Eyes transitions.
The one-code margin over the single matched control in the second
framing supplies no predictive decryption evidence.

All calculations use the full 1,036-symbol corpus, with the selected
header and one primer accounted for explicitly. Indices are zero-based
and header-inclusive. The audit independently checks the joint
minimization, but does not repeat the native 16-million-description
structural scan. Exact corpus, code, chart and attaining-key hashes are
recorded in the result and audit receipts.
