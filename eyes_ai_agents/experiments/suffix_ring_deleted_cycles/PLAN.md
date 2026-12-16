# Closed paths on each deleted-label ring

Under N927, fix the middle label b. Each observed triple (a,b,c)
assigns an unknown jump to the directed edge from a to c in the
ring with b removed. Edge sums around closed walks are zero mod 82.
Distinct endpoint labels have distinct positions on this reduced ring.
Treat identical triples as identical variables and optionally merge
the exact 93 N933 equal-input hypotheses. Do not merge other windows.

Build spanning-forest cycle equations and inequalities for all
pairs of distinct vertices in one forest component. Solve their
linear equations over GF(2) and GF(41). If a required nonzero
distance is identically zero over GF(41), impose it as 1 over GF(2).
Report contradictions and any exact observed nonzero jumps forced
by this relaxation. This is an algebraic consequence of the two-output
ring model and the chosen assumptions. It does not impose a common
base circular order across all deleted rings.

Use both exposed full 1,036-cell N927 controls and the full Eyes.
Test two policies per case (literal triples only, then all 93 ties).
Check every generated constraint on the two generating rings, and
compare elimination with a bounded brute-force tiny linear preflight.
No key search, language, holdout or more than one pass per policy.
Use zero-based, header-inclusive, half-open coordinates. Save exact
input, source, model and code hashes and the forced jump locations.
