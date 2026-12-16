# One deck with a shared reset or a per-panel phase

Test whether the N1227 short fixed-clock alignments can use
one physical deck. At an aligned pair with equal code and
consumed positions i,j, the common-reset model requires
g^(j-i)(left label) = right label. For an 83-cycle allow an
unknown phase offset delta on the right as a relaxation:
position(y)-position(x) = j-i+delta mod 83. Compare these
against prior independent-deck results. This is a necessary
component test. Global deck placement may need an exact lift.

Use E1/W1 at exact edit budgets 7 and 8 and E4/W4 at 9,
with both raw starts. Earlier budgets are already excluded
under independent entries. Search complete aligned rows and
count skipped subtrees by their exact number of alignments.
Use 500,000 tested prefixes or 65 seconds per comparison,
with up to six processes. A partially covered census does
not exclude the remaining paths. No language or plaintext
tie is supplied. All 1,036 corpus cells were previously seen.

Check phase support against explicit four/five-card clocks
on tiny examples where applicable, and retain the true
phase on arbitrary-shuffled physical 83-card plants. Check
the phase-zero arbitrary-cycle condition independently.
Complete and replay a surviving exact 83-cycle chart if
the target leaves any. Keep the cap and corpus hashes.
