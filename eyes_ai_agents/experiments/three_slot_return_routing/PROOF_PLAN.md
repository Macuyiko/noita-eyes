# Independent proofs and shorter W3 witnesses

The archived blind controls replay and CP-SAT reports
both near-star orientations infeasible on full W3.
Before calling this an exclusion, build a separate
Boolean encoding with one-hot first-emission times,
physical inverse-slot recurrence, and generic next-use
arcs. Test pinned full planted controls in it. Omit
the 39-generic-input capacity constraint initially.
An UNSAT proof for that relaxation also excludes the
actual family. If the relaxation is SAT, check the
original capacity separately. Use a 30-second native
budget and an independent DRAT checker. UNKNOWN or
unchecked proofs stay open.

First use the archived CP-SAT model to shrink each
infeasible interval. Binary-search the end with the
start fixed, then binary-search the start with that
end fixed. Use four seconds per query. Confirm the
two immediate trims with complete physical replay if
possible. Only then call the interval inclusion-minimal.
This is a diagnostic search, with all values exposed.
It does not move or omit any cell inside the interval.

Prove UNSAT independently on the selected subinterval
if possible, or on the unchanged full panel if needed.
An excluded subinterval rules out the full panel under
the same mechanism, because any full fit restricts to
a local fit with an unconstrained entry deck. Record all
query intervals, results, logs, DIMACS and proof hashes.
