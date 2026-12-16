# Pair geometry for the 28 triples

Place each triple on one unordered pair of eight vertices. Each
relative map must be induced by a permutation of the eight vertices.
Within each triple the slots can move arbitrarily. Use the four N577
maps with all input already exposed. Test both unrestricted vertex
permutations and the narrower case where the stutter is induced by
one vertex transposition. A replayed assignment is compatibility.
INFEASIBLE excludes only that geometry and the specified map policy.

Use one exact CP-SAT job per target case and one per control case,
one worker and 12 seconds each. A fresh plant uses four sparse maps
with matched sizes and a stutter with one vertex transposition, while
the local slot moves are independent. Test both known and blind
plant recovery. Validate the corpus edges, group capacity and each
observed action by independent literal set-of-vertices replay.

The initial exact runs gave UNKNOWN on the blind plant and both targets.
Use two independent follow-up encodings. In the first, fix the stutter
swap to vertices 0 and 1 by vertex renaming and remove the first-label
gauge. In the second, discard vertex incidence and require only the
induced cycle type, six transposed pairs and sixteen fixed groups, for
the stutter's quotient permutation. A witness for the second is only
compatibility with this weaker hypothesis. The same blind plant is
run in both encodings, with supplied coordinates checked in the
cycle-type model. One 20-second worker per case, no selection on
scores. Preserve the initial receipt.
