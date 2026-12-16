# Global last-visit constraints for arbitrary tape rewrites

The global CP-SAT model reached active search on both exposed N1113
control cases. Both calls ended UNKNOWN without a candidate. The Eyes
were left untested under this solver.

The model keeps the 83-slot tape, private starting tapes, and one
arbitrary reversible rewrite shared by the panels. At a time t,
write the unrolled position as 2R[t]−t, where R counts right moves.
The change of direction at t equals the test U(c[t−2])=c[t].
For two positions i and t, equality modulo 83 follows from their
relative count of right moves. For the recorded lengths, the
possible signed displacements of a revisit are 0 and ±83.
The solver adds that a visit to the same slot requires the rewrite
of the earlier eye unless a more recent visit intervenes. Edge
ambiguity would be checked by literal replay at candidate time.
A failed replay would exclude that entire rewrite permutation,
which determines the route, before trying again.

Both cases use the first seven panels of the pinned N1113 plants.
The separate known-key preflight reaches OPTIMAL and recovers every
training move with the planted key supplied. Then the blind calls
start from new models and use 16 workers, no key hints, and a
120-second requested budget per case. The native calls return at
about 123.4 seconds each. Neither case reaches the W4/E5 evaluation
or admits the target.

| Control | Constraints | Search started | Native branches | Result |
|---|---:|---:|---:|---|
| 111301 | 98,945 | 8.23 s | 107,834 | UNKNOWN |
| 111302 | 98,879 | 8.33 s | 46,972 | UNKNOWN |

The independent check covers 13,860 possible relative right-count
cases and 50,012 comparisons on the two physical controls. It replays
both known tapes forward and backward and confirms the active search
markers in the native logs. This was a diagnostic on exposed
controls, without a key-recovery or exclusion claim. All 1,036
target symbols were loaded to verify the corpus hash and shape.
Coordinates are zero-based and header-inclusive.
