# Two candidate locations for the Caboose gap

The 210 frozen-map flank probes yield at most one known-map
prediction before a contradiction in any one flank. The two
W1 copies and the two E2 copies all repeat their second seed
eye at normalized offset 10. Beyond that, a newly appearing
value repeats at E2 offsets 12 and 17 but W1 offsets 14 and
19. This supplied the candidate two-cell shift.

Across all four copies, exactly two of the 73 tested one-gap
or no-gap alignments give the same repetition pattern through
21 normalized cells. Both remove two cells in W1 at the same
relative boundary in its two copies. The no-gap alignment
first disagrees at normalized offset 17.

| Candidate | First W1 copy | Second W1 copy |
| --- | --- | --- |
| Relative offset 11 | [51:53) | [81:83) |
| Relative offset 12 | [52:54) | [82:84) |

Frozen continuation preserves the four-copy pattern through
24 cells for both candidates. The three extra columns are
new values in all four copies, so they offer no new predicted
mapping. Both candidates fail at normalized offset 24, where
W1's second copy repeats the value at normalized offset 15
and the other three do not. The continuation does not resolve
which boundary is correct.

These are observed repetition-pattern alignments with an
explicit edit budget. They provide two concrete candidate
locations for the previously unlocated gap. They do not prove
that the source author meant these coordinates, that W1 has
an extra plaintext word, or that the four copies share a
plaintext. All 1036 cells had already been seen. All coordinates
are zero-based and header-inclusive, and intervals are half-open.
The independent checker replayed all 210 frozen flank probes,
73 gap cases and both continuations. Input and program hashes
are in the three result files.
