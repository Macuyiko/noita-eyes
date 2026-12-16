# N390. Forced decoding and adjacent doubles

All 32 N389 cases leave 512 of 1027 body cells assigned to equality
groups or switch symbols. Forced decoding assigns none of the other
515 cells and merges none of the 135 fixed group head components.
No fixed head is forced onto either switch slot. At each internal
next state, the previous card is not forced onto any active head.
An independent graph-component replay checks all four statements.
It also checks that a known switch head does not force any first
body assignment when the raw header is used for the gate.

This only tests contradictions implied by transport equalities.
It does not prove that the inequalities can all be satisfied.
The 135 fixed group head components are symbolic. At most 81
physical slots are available outside A/B, so at least 54 reductions
are needed through head merges, each requiring common shuffles.
This is a physical bound, not a claim about the language alphabet.
The no-double requirement assumes any symbol is available at each
reached state. All data were exposed. The initial fixture conflated
card nodes and virtual heads, failed before target evaluation and
was corrected by giving the virtual heads their own nodes.
