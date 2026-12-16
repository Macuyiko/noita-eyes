# Chart-free source constraints for relative-coordinate feedback

The unexplained rank chart leaves more room than the tested atlas
in N1141. Both decoders retain necessary source alignments in
every profile when the nine starts are independent. Under the
projective rule, all four profiles fail if the panels share
one start. The surviving independent-offset assignments still
need a single physical rank chart and a consistent inner table.

## Equalities valid for every rank chart

For the step ratio, a return A–B–A always has code −1, even
under an arbitrary bijection of the 83 eyes to field ranks.
There are five such cells at W2[23], E3[29], and W3[28], [78],
[96]. These are the only step-ratio equality class that crosses
raw positions. The projective rule instead gives code 1 for
those same cells. It also has one class of nine returns to
the third-most-recent distinct eye, which all give infinity.
These are its only cross-time classes. All nine panels share
the same raw-4 starting convention under both header treatments.

For four distinct eyes, the projective expression is invariant
under the four permutations that preserve its cross ratio,
including the identity. This is an identity of rational
functions, so the scan does not approximate it by trying a few
rank charts. Conversely, normalize every numerator and denominator
as a signed product of differences between the unknown ranks.
Unique factorization separates distinct rational functions.
To show that distinct expressions cannot agree on every
bijection over GF(83), cross-multiply their difference and
multiply by the Vandermonde product on the distinct raw labels
involved. There are at most eight labels. The resulting
nonzero polynomial has degree at most nine in each variable.
It cannot vanish on the entire field grid, and a nonzero
evaluation has distinct ranks and extends to a full chart.
Constant infinity is handled separately.

This establishes the exact inventory of pairwise code
equalities forced by the formulas alone. It supplies no converse
at the level of plaintext because different codes may be
homophones. It also leaves joint relations between distinct
rational functions available for further analysis.

## Exact source filtering

The test permits every normalized source start within the
cached English and Finnish Grimm collections. Repeated
symbolic codes require equal characters, with no assumed
plaintext equalities from the long isomorphs.

| Profile | Step ratio, common starts | Projective, common starts | Projective, independent starts |
|---|---:|---:|---|
| English letters | 11 | 0 | Compatible with the necessary equations |
| English with spaces | 2 | 0 | Compatible with the necessary equations |
| Finnish letters | 33 | 0 | Compatible with the necessary equations |
| Finnish with spaces | 10 | 0 | Compatible with the necessary equations |

For the projective case, exact pair projection joins first reduce
the E1/W1/E2 domains. Within those surviving domains, imposing
all three mutual joins gives 16, 68, 25 and 10 compatible opening
triples in the table's profile order. Some of those triples may
fail when extended to all nine panels. The search finds two complete assignments
in every profile without reaching the node limit. The stored
assignments are candidates for a stronger chart test. The source
scan does not search the 83! charts, and these assignments can
fail when additional physical code collisions are imposed.

Two physical controls use independently shuffled rank charts
outside the N1141 atlas. The control filters retain their true
source starts, and both physical plaintexts replay through their
generating charts. The control's known source offsets are not
assumed unique under the necessary equations.

The independent audit reconstructs the symbolic inventory with
signed factors, tests it under 128 arbitrary chart evaluations,
reconstructs the offset filters and verifies all retained source
assignments. The full `data/corpus.json` and cached sources were
previously examined. Coordinates are zero-based, header-inclusive,
and half-open. Source starts refer to the normalized books.

This result excludes a shared projective source start in the
tested books for any chart. It does not identify the historical
source or exclude independently placed text under an arbitrary
chart. In N1141, the separate exclusion over the fixed chart atlas
already allowed independent starts.
