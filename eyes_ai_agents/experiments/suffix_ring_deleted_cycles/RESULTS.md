# Closed paths do not anchor any nonzero Eyes jumps

For the reversible two-output ring model, each fixed deleted label
gives a separate 82-slot coordinate system. On that reduced ring,
signed jumps around a closed path must add to zero modulo 82.
The full Eyes ciphertext contains eight independent cycles in these
graphs. Five are immediate returns, which already force jump zero.
The three longer cycles involve two, three and four transitions.
The two-transition cycle gives an exact inverse relationship
between the jumps at trigrams (43,4,58) and (58,4,43).

| Dataset | Cycles | Triples on cycles | Of those, used by the proposed equalities |
| --- | ---: | ---: | ---: |
| Plant 0 | 13 | 15 | 4 |
| Plant 1 | 17 | 18 | 5 |
| Eyes | 8 | 14 | 0 |

Merging all 93 proposed equalities reduces the 900 literal Eyes
triples to 807 jump classes. It leaves the closed-path equations
at rank eight in both GF(2) and GF(41). No observed nonzero jump
is fixed by this relaxation. An independent connectivity audit
also found that the Eyes cycle triples have no path to the tied
triples even through chains of shared unordered endpoints. The
corresponding reach counts for the plants are seven and six.

The separate cross-deletion check includes 138 Eyes pairs with
the same unordered endpoints. Same-direction jumps can differ
by at most one. Reversed jumps sum to 81–83, with sum exactly 82
when the deleted label is the same. The signed path calculation
finds no jump with a channel to its own opposite sign and hence
no narrower individual range or midpoint lock in any case.

All constraints replay against both generating rings. The
elimination preflight compares 108 small systems against exhaustive
enumeration. The connectivity checker rebuilds the graphs from the
full 1,036 cells in each dataset. Coordinates are zero-based,
header-inclusive and half-open. All data are exposed, and no
common ring compatibility, key or plaintext follows from these
relaxations. Hashes appear in result.json, reverse.json and audit.json.
