# Joint translation constraints on the three inside-window maps

Each individual Eyes map survives the elementary partial
permutation test. For every subset of the three maps, check
joint translation feasibility over GF(83), allowing an
independent displacement for each window. Add both opening
state symbols as in N933. Eliminate displacements by subtracting
each window's first equation. An implied equality of distinct
label ranks certifies joint impossibility. If no forced equality
is found, report that relaxation only. Produce a certificate
over the original map edges for every exclusion.

For each translated window, all aligned skip bits must match.
For every nontranslated window, no aligned pair can both skip.
Any pair of windows excluded from joint translation therefore
cannot both contain simultaneous paired skips. Use the same
finite check on both full controls and compare with the literal
generate-and-decode traces. No solver retry or new tie assumption
in this step. Coordinates and hashes as in the first plan.
