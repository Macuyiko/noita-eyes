# Forced plaintext runs for the exceptional two-table decoder

Test the same 45 direction selectors and exception radii 0..3 as
N1138. Each state/eye pair belongs to one component under all 178
hypothesized plaintext ties. A component forces the same decoded
meaning regardless of how the chart is completed. On raw [2:n)
in every panel, count the longest run in one forced component and
the largest forced component's total coverage. Both first-symbol
framings have the same state at these positions.

First test every selector that can make 27 meanings available
in both tables. Next test whether allowing one false tie opens a
plausible reading. A single deletion can increase availability
capacity by at most one, so enumerate all descriptions with
original capacity at least 26. Deduplicate selectors modulo
renaming both states and test every individual tie deletion.
Do not impose universal no doubles beyond the observed stream.

Apply the same exhaustive selection and deletion procedure to
the first N770 control. Use the two N1137 physical controls at
their true selectors to test the forced-run calculation and compare
it with the actual plaintext runs. These positives are known-key
calibrations. All previously seen Eyes and tie coordinates are
retrospective. Compare with the full cached English and Finnish
prose references using one normalization for repeated spaces.
Exclude only literal one-meaning-per-character readings of a
tested reference when a necessary forced run exceeds its maximum.
Do not infer a language or tune the tie policy after scoring.
