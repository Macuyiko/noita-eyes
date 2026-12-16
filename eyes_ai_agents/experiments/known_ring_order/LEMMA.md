# Backward-gap equivalence

Fix a circular input ring R of length L. For each destination p, let G(p) be
the least positive distance back to another occurrence of R[p], allowing L
when that character occurs only once. Let a strictly positive move d<=L start
at p-d modulo L and end at p.

The forward next-occurrence encoder selects that destination if and only if
d<=G(p). If d>G(p), the previous occurrence p-G(p) lies strictly inside the
traversed arc and stops the encoder earlier. If d<=G(p), there is no occurrence
strictly inside that arc; equality puts the previous occurrence at the starting
position, which strict advancement permits.

With an output ring of N distinct labels at unknown positions q(c), any true
move d<N is uniquely (q(current)-q(previous)) modulo N, with panel start using
the fixed output position0. For the supplied114ring, G<=66<83, so this applies
to every possible supported input character. Input-position recurrence plus
the backward-gap inequality is therefore an exact feasibility encoding for
that fixed ring and unknown output order, not merely a necessary relaxation.

This derivation does not identify the source ring, output order or reset as
Noita facts. Tiny proof/encoder checks and known-source traces validate mechanics;
blind recovery still requires the separate full-size capability gate.
