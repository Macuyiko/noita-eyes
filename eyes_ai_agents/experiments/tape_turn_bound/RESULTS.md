# An exact bound on turns for any fixed rewrite permutation

The Eyes can force at most **170 direction changes** under any single
rewrite permutation shared by all nine panels. Direct 8-bit printable
ASCII would need at least 223 changes with raw 0 as the starting eye,
or 221 with raw 0 external. Direct 7-bit letters, digits and spaces
would need 261 or 259. These readings of the move stream are impossible
in this tape model.

## Derivation

In the N1112 model, a turn at raw t enters the slot read at raw t−2.
The slot now holds U(c[t−2]), where U is the permutation applied on
departure. Unique decoding forbids the other direction from producing
the same eye. Therefore the head turns exactly when
U(c[t−2]) equals c[t]. This test depends on neither the starting tape
nor its length, as long as left and right neighbors are distinct.

Count each ordered lag-two pair (a,b). The number of forced turns
for U is the sum of counts selected by edges (a,U(a)). An integer
assignment and its dual certify the exact maximum of this sum. The
maximum is attained as a score on the hypothetical permutation.
Additional site constraints may prevent that permutation from
describing a real tape and can only lower the physical maximum.

Any run of n adjacent printable 8-bit characters requires at least
2n−1 bit changes. Every character has a zero high bit and at least
one one, so each contributes a rise between consecutive high bits,
with a fall before the next rise. Reading the bits in reverse order
gives the same lower bound. All 7-bit letters, digits and spaces
contain a fall in most-significant-first order, which gives the same
count. Other printable 7-bit ASCII includes opposing monotone words,
so its lower bound is only n. Reflection of the tape interchanges
the bit values and preserves all change counts. The calculation
allows each panel its own byte alignment and ignores partial
characters at either end.

| Direct move representation | Raw 0 starting eye | Raw 0 external |
|---|---:|---:|
| Maximum changes allowed by the Eyes | 170 | 170 |
| Minimum for printable 8-bit ASCII | 223 | 221 |
| Minimum for 7-bit letters, digits and spaces | 261 | 259 |
| Minimum for all printable 7-bit ASCII | 135 | 134 |

A fresh physical control drives the same tape mechanism with
8-bit ASCII. Its actual route has 517 turns and the upper bound
is 517. A global label renaming preserves the Eyes bound exactly,
as it must. The audit verifies the bound with 34,445 dual
inequalities, separately derives the bit-count thresholds and
replays the entire physical control.

The sole analyzed corpus is the full 1,036 Eyes symbols, with header
treatments explicit and coordinates zero-based and header-inclusive.
All Eyes data were previously exposed. Input, code, and control-key
hashes are recorded. The result applies to reading absolute left and
right moves as bits under one shared rewrite. A different bit encoding,
all printable 7-bit ASCII, or a different update remains open.
