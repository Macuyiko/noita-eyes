# N934 glyph-defined circular orders for the shared-ring cipher

Use the full N927 two-output jump rule and the 93 inside-window
ties from N933. Instead of fitting an arbitrary 83-item order,
generate the finite family defined by:

- One common ordering of the five eye directions, all 120 choices.
- All six priorities of the three original quinary positions.
- Independently reverse each position's digit order, eight choices.
- Ordinary lexicographic traversal or reflected five-ary Gray
  traversal, both defined over the complete 125 triples.

After traversal discard values 83 through 124 and use the
remaining order as the ring. Reversal and rotation of a ring
preserve all input equality tests, so canonicalize and deduplicate
only those symmetries. This evaluates 11,520 descriptions before
deduplication. All complete distinct rings receive the same full
93-equality evaluation per dataset. Record maxima per alignment,
joint maximum, complete matches, and the full physical replay of
the lexicographically first maximum. Report the other two scores
at all H3 maximizers as an exposed diagnostic.

Generate two planted full-length controls within this family, one
lexicographic and one reflected traversal, using deterministic
random input groups tied at the selected equalities. Retain the
same first three cells as the Eyes for each panel. No known key
is fed to the census. Recovering a generating order up to symmetry
checks coverage but does not require it to be the unique match.
Compare the complete census with an independent direct traversal
and physical jump implementation. Verify input and corpus hashes,
all 1,036 cells each, raw zero-based/header-inclusive coordinates.
60-second guard per dataset measured alongside the census.
No language fit or unobserved-data prediction. All data exposed.
