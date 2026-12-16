# New isomorphic windows after dropping one quinary digit

Dropping the first digit exposes one exact match of length at least
16 in the forward, nonoverlapping scan. It is **W2[49:65) versus
E5[36:52)** with 13 distinct projected labels and three repeated
positions. Its two intervals cover 32 of 1,036 cells, or **3.09%**.
No such match appears after dropping the middle or last digit.

This is a defined coverage measure for matches **created by the
projection**. The two windows must admit a bijection in the reduced
alphabet, differ literally in that alphabet, and fail to admit a
bijection on the original eye values. Count repeated positions as
length minus distinct projected labels. Coverage is the union of
cells meeting the length threshold and the chosen repeat threshold
of 3, 5, or 7. Overlapping discoveries never count a cell twice.
The original community metric behind the 75% figure remains unknown.
The 3.09% measurement does not replicate or refute that figure.

The newly exposed match has a direct raw conflict. W2[56] and W2[60]
both read 62, while E5[43] and E5[47] read 72 and 22. The two values
on the E5 side both reduce to 22 after the leading digit is dropped,
so the conflict disappears. There is no corresponding match with
at least five repeated positions anywhere in the corpus.

The search considers every pair of panels, including disjoint
within-panel windows, in forward order. At every endpoint pair it
suffices to check the longest valid projected suffix. If a shorter
suffix has a raw conflict, is nonliteral, and meets a repeat floor,
the containing valid projected suffix retains all three properties.
All positions are zero-based, header-inclusive and half-open.

Two fixed sets of 64 global label renamings receive exactly the
same search. Every renaming preserves the full raw repetition
patterns and overlaps. The second set also preserves the total
count of every numeric label, hence the aggregate projected
histograms. For the leading-digit drop alone, seven and four
controls respectively have more repeats than the Eyes' strongest
window, with six and seven ties. Wider searches across all three
axes produce control maxima of 10 and 14 repeated positions.
This descriptive comparison gives no evidence for the specific
leading-digit match.

Two planted 47-cell projected alignments are recovered, with the
reported windows either exactly locating the plant or containing it
along the right diagonal. The independent audit enumerates starts
directly for all three axes on the Eyes, both plants and a fixed
draw from each control family. The full 1,036-symbol corpus and
the general projection clues were already exposed. This is a
structural census, with no held-out plaintext or key recovery claim.
