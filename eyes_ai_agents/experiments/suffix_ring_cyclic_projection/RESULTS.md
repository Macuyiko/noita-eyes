# The 93 local clockwise-order restrictions are jointly satisfiable

The Eyes rejects 3,464 of 6,928 local cyclic orders summed across the
93 equal-jump ties. A shared clockwise order still satisfies every
tie's local spacing check. Glucose found one in 0.006 seconds of solver
time. Both planted datasets also admit orders in the projection.

| Case | Ties restricting local order | Local orders rejected | Exact ties after filling open positions |
| --- | ---: | ---: | ---: |
| Plant 0 | 90 | 3,472 | 3 / 93 |
| Plant 1 | 88 | 3,392 | 4 / 93 |
| Eyes | 93 | 3,464 | 5 / 93 |

The last column uses the active labels in the returned order followed
by unused labels in ascending order. A separate spacing check shows
that **no placement** of the unused labels could repair any of these
three particular orders. They violate 23, 17 and 18 modular rank
dependencies respectively. Each actual generating ring passes all of
its dependencies.

For the Eyes, equal jumps at E4[75] and E5[76], and at E4[77] and
E5[78], jointly require matching numbers of arc omissions. The two
E4 arcs run from 60 to 75 and back, and the E5 arcs run from 25 to
42 and back. Before deletion each pair covers one complete circuit.
The returned order puts neither E4 omission inside its respective
arc, and both E5 omissions inside. The two rank equations therefore
cancel on the left and leave minus two on the right. No choice of gaps
can change those four clockwise inclusion decisions.

The projection checks each tie with independently chosen gap lengths.
This test leaves open whether another shared clockwise order and one
set of gaps satisfy all ties. The short omission dependencies provide
constraints on that search, and no plaintext was recovered.

The independent audit verified all CNF clauses under each saved order,
recomputed full exact jump scores, and independently counted local
orders via possible gap allocations. The preflight covered 2,624
small-ring order and coincidence cases. All three full, exposed
1,036-cell datasets were used. Exact input, key, formula, code and
certificate hashes appear in result.json, audit.json and spacing.json.
Coordinates are zero-based, header-inclusive and half-open.
