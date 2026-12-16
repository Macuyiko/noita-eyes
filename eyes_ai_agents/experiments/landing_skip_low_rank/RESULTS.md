# At least six distinct tied landings must skip

The skip-on-landing model cannot satisfy all 93 proposed equal-input
matches with at most five distinct skips in the tied windows. The
excluded scope includes arbitrary shared rings and all globally
unambiguous codebooks. The condition counts literal trigrams, so
multiple occurrences of one skipped trigram count once.

## Reusing the ordinary rank matrix

Only rows touched by a skipped landing change. The new elimination
uses the ordinary matrix once and searches a reduced space in which
each changed row adds one residual coordinate. The Eyes experiments
used at most 11 coordinates instead of 70. The 288 preflight states
agree with full-size elimination, and the new method lifts each
collision certificate back to the original equations. On the 96
pinned Eyes states sampled for the benchmark, full elimination used
0.696 seconds and the reduced updates used 0.296 seconds.

The explicit five-skip search was still unfinished at its 180-second
guard. It visited 59,183 states under that cap, with 53,534 new
rank evaluations across the experiment. Both controls preserve
their first survivors at their true two and three skips.

## Verifying the five-skip exclusion

Each original-row collision certificate also rules out any mode
assignment making the same choices on the rows used by that
certificate. Deduplication yielded 1,403 distinct clauses. The five
chord-log tables gave another 70 clauses, with 1,491 for the
sequential count bound. Glucose proved the resulting formula
unsatisfiable in 0.502 seconds, with no new collision queries.
That solver time excludes the earlier certificate generation.

The independent audit reconstructed all 2,964 clauses, including
the counter, and verified the DRAT proof against the archived
821-variable CNF. The rank audit verified every underlying rank
certificate directly from the original tied trigrams. Explicit
branch enumeration remains recorded as UNKNOWN at cap five, while
the separate verified clause proof settles that exact scope.

All three datasets use the full 1,036 cells and all data are
exposed. The ties are hypotheses, and cases with six or more
distinct tied skip modes remain open. There is no Eyes key or
plaintext. Coordinates are zero-based, header-inclusive and
half-open. Exact source, formula, code and proof hashes are in
the JSON artifacts.
