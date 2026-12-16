# Literal reversibility certificate and longer suffixes

For each frozen alignment and both entry conventions,
find a differing output followed by a maximal matching
literal suffix inside the aligned equal-input interval.
With reversible per-input transitions, equality of input
at the divergence and all intervening cells guarantees
different states after the common suffix. This needs
neither perfect isomorphism nor shared panel reset.

Also prove the reverse-decoding variant. If each
destination state and emitted output uniquely identify
the preceding input, equal terminal states and an equal
output suffix imply equal states before that suffix by
backward replay. Only the single tie at the preceding
divergence is needed in this case. This variant applies
to output-only suffix memory.

Extend the partial relabeling search to lengths 9
through 32 with the same word and time restrictions.
Retain all actual matches and exact proofs, with no
new input alignment selected. Add a finite reversible
control for the direct proof and a reversible
reverse-decodable control where one untied divergent
input allows the histories to merge. The corpus and
coordinate scope is unchanged.
