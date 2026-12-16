# Translation obstruction in the aligned two-output states

Keep N942's landing-skip rule and the three N933 contiguous
equal-input windows. Include the two initial state symbols of
each window when constructing the observed partial label map.
The codec is translation-equivariant and reversible for each
fixed code. If both state ranks differ from their aligned copies
by one common displacement at any boundary, that displacement
must hold throughout the window. Check from the full data
whether each partial map can be a translation in a cyclic group
of order 83. Report explicit label witnesses.

When a window cannot be a translation, mark its two aligned
states as having different directed rank gaps at every boundary.
Both sides skipping under an equal input would force those
gaps equal, so forbid double skips on that window. Count these
constraints and check the known N942 generating rings. Exhaustively
check equivariance and fixed-code inversion on small prime
rings. No assumption of identical plaintext outside the
three equality windows. No claim of arbitrary-family exclusion.

All three full exposed 1,036-cell datasets are checked. Exact
coordinates are zero-based, header-inclusive and half-open.
Record inputs, control keys, code and sufficient witnesses for
independent audit. No substantial solver search in this step.
