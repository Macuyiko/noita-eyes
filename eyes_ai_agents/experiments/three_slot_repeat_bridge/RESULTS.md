# The E2 repeated word excludes every one-parent three-slot recipe

Within the N974 three-slot assumptions, no tree with all nonspare
attachments at the head or tail of a single parent can reproduce
the full actual E2 body while satisfying all 30 proposed H1 input
equalities. This holds for arbitrary E2 starting deck and without
fixing the sizes of the three leaf pools. The restriction that the
30 corresponding inputs truly agree is essential to this scope.

H1 aligns E2 raw [41:71) with [76:106). The complete E2 body is
raw [3:118), including the cells outside those windows. The model
aligns internal consecutive-use arcs and uses local origins to
continue each repeated input through the intervening five cells.
A separately encoded Boolean model forces direct chain reachability
between paired cells. Two DRAT proofs establish UNSAT on the same
front-to-back and mirrored physical conditions:

| Exact formula scope | Clauses | Verified result |
| --- | ---: | --- |
| N977 fixed 27 spare, 9 head and 4 tail leaves | 498,199 | UNSAT |
| Necessary relaxation with no pool limits | 491,537 | UNSAT |

Dropping the limits keeps every valid one-parent recipe and admits
extra hypothetical chains; infeasibility of this weaker formula rules
out all choices of pool sizes in that family. Trees with multiple
parents and alternatives to H1 remain outside the exclusion.

The frozen source978000 pinned replay and blind replay each match
all 115 cells and 30 ties. Blind CP finishes in 44.19 s, with
16-worker search starting at 4.51 s. Actual CP closes in presolve
after 2.97 s. The independent pinned Boolean model checks all
539,400 clauses and physically replays the source. Small exact
projections agree with literal input word equality in all 2,187
checks. The actual DIMACS formulas regenerate byte-for-byte.
The independent checker verified both archived DRAT proofs again.

Raw coordinates are zero-based, header-inclusive, half-open. The
sole corpus has 1,036 previously exposed cells. Neither the H2/H3
alignments nor a shared reset is imposed. The exclusion does not
identify a historical key or plaintext.
