# Move-to-front with a top-card exception

New rank-dependent orientation rules, distinct from N619's constant flips.
41 two-faced cards plus one auxiliary eye J. Ordinary input rank r emits
the front face, moves that card to the front, flips all cards by bit g,
and gives the selected card an additional flip f0 if r0, f1 otherwise.
Test the two nonconstant choices(f0,f1)=(0,1),(1,0), g0/1, auxiliary all-card
flip A0/1: eight new schedules. Auxiliary leaves card positions unchanged.
The constant f0=f1 cases are already excluded by N619. Fixed-rank operations
are reversible position permutations and preserve isomorphism. Initial
decks, face assignments and orientations are arbitrary by panel.

After any ordinary emission the current top card is the card just emitted.
Hence r0 at a later step iff its candidate face pair contains the previous
ordinary eye. For consecutive emissions i<j of a candidate card, face
change must be g*(ordinary steps in[i:j))+A*(J steps in[i:j))+f_at_i modulo2.
f_at_i is computed from the previous ordinary eye before i. If i is the
first ordinary event in the framed panel, leave its rank class unconstrained
and do not use this transition as a witness. This avoids assuming initial
top identity. Card rearrangements of other cards are irrelevant as long
as the selected card becomes top and auxiliary does not replace it.

For each new schedule, starts0/1/2 and all83 J choices, find an ordinary
eye lacking all81 possible mates; store exact projected-gap witnesses.
If no such eye exists report UNRESOLVED, not compatible or excluded by a
different test. No solver, language model, alphabet cap or PT equalities.
Two fresh full-shape physical examples per schedule (sixteen) must retain
all generating pairs. Known-state forward/backward replay and direct raw
gap/prior-eye audit, without producer clocks. Same finite scan on one
global relabeling, invariance only. Full1036 sole corpus, all exposed,
raw zero-based/header-inclusive/half-open interval conventions. No further
rank splits or extra flip mechanisms after target evaluation.
