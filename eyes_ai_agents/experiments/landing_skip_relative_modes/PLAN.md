# SAT refinement using relative skip modes

Use the full Eyes and the same 93 N933 tied inputs and N946 mode
tables. Reuse N947's verified original-row rank certificates.
For a tie the coefficient row depends, up to nonzero scaling, on
the difference between its two skip bits. Introduce Boolean
indicators for relative modes -1, 0 and +1. A collision condition
requires only the relative mode in its contributing ties and
the presence of any contributing midpoint, so one clause can
exclude more absolute mode assignments.

Start with the N947 certificates converted to relative-mode
clauses. Confirm that the relative-mode encoding preserves both
known N942 planted skip vectors using their own certified
libraries. On the Eyes, run incremental Glucose4 with caps
6 through 10 in order, carrying new clauses forward, with no
more than 40 seconds and 8,192 new rank queries per cap. Stop
at the first inconclusive cap or collision-free assignment.
Independently verify all claimed UNSAT results against their
archived CNFs using DRAT, with a 45-second proof-check guard.

For a collision-free assignment, independently compute the full
rank nullspace and normalize labels 17 and 36 to ranks 0 and 1.
Enumerate all active placements if at most two free rank
coordinates remain. For distinct placements test unique code
assignments on every observed triple having its three ranks
known, and verify if any such placement keeps the tied skips.
If the active ranks cover all labels, replay the whole trace.
Otherwise report the remaining inactive ranks explicitly.
An active reconstruction alone cannot establish a cipher key.

All three 1,036-cell traces and ties are exposed. No language,
smaller-codebook or full-family assumption. Record original-row
certificates, clauses, results, exact hashes and zero-based,
header-inclusive, half-open coordinates.
