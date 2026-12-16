# Previous-eye state and universal avoidance of doubles

In this model the state after a body read is a fixed class of
the emitted eye. Equal input at equal state must emit the same
eye. The full policy ties E4 raw68 and W4 raw71. Their previous
eye is 26 in both cases, but they emit 79 and 63. Thus the full
policy is impossible for any number of previous-eye classes,
even without the universal no-double rule. Both gap variants
contain this tie.

For the trimmed policies, a reversible update and universal
avoidance of adjacent doubles force an 83-vertex graph to be
colored by the state classes. Each graph has 903 edges. Saved
eight-color assignments pass literal edge replay. Independent
exhaustive color search refutes seven in 251 and 662 nodes for
gaps 11 and 12. This proves a lower bound of eight states in
this visible model. The coloring alone supplies no code table.

A further necessary constraint applies to any physical key of
this kind. Every input permutes states, so each class receives
exactly one incoming transition for each input. A transition
into class B must emit a symbol in B. It cannot come from B,
since repeating its input at the same state would emit a double.
Each other source state contributes at most |B| transitions
by injective readout. Therefore an input alphabet of size K
requires K <= (H-1)|B| for every class B, with H states. For
example, with eight states and 37 inputs every class needs at
least six output labels. This is a model constraint and does
not estimate the Eyes alphabet.

The audit independently rebuilds generating ties and the
trimmed inequalities, checks hashes, replays the eight-color
assignments and runs an alternative bounded exact search.
It confirms all tied cells have a preceding body eye.
The 1,036 cells were previously exposed. Coordinates are
zero-based and header-inclusive. Both equality policies are
plaintext hypotheses.
