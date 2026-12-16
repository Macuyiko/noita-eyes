# Blank-swap translations on any84-element position group are excluded

The three corrected long-passage input-word hypotheses exclude a concrete
short reversible construction:83 distinct tiles plus a blank, positions
forming a group of order84, with each input moving the blank by one fixed
group translation and emitting the tile exchanged with it. The group may
be nonabelian; any subset of nonidentity offsets and any input alphabet
size are allowed. A common unknown initial layout/reset is required.
No actual cipher, key, plaintext or language is identified.

This is not an exclusion of arbitrary sliding-tile graphs, state-dependent
movement, silent moves, repeated tile labels or independently shuffled
panel initializations. It is distinct from N322's bipartite-grid parity
obstruction: there is no nearest-neighbor or bipartite assumption here.
In blank-relative coordinates these fixed translation moves are fixed
tile permutations and guarantee repeated-word isomorphism, despite the
large hidden tile state.

## Exact model-to-linear reduction

Take blank coordinate0 and assign one unknown distinct initial coordinate
q_j to each tile, with blank token0 and eye c represented by token c+1.
Ciphertext alone determines symbolic blank-token edges: when c is emitted,
the blank moves to c's current token position and c moves to the previous
blank token. If that edge is a->b, the group input is q_a^-1*q_b.

For abelian positions, equal inputs give the exact integer row
q_b-q_a-q_d+q_c=0 for two edges a->b,c->d. In a nonabelian position
group, the same row holds after any homomorphism to an additive prime-order
group. These are input equality hypotheses, not ciphertext facts.

The three assumed words are offsets1..length-1 within:

- E2[39:71] and E2[74:106].
- E4[57:90] and E5[58:91].
- E4[68:102] and W4[71:105].

No first-cell input ties, overlapping extra E4/E5 map, Caboose or language
constraints are used. The trimmed stutter is separately added as a fourth
hypothesis and leaves the exclusion intact. Payload offsets0,1,2 are
separate common-reset interpretations; all six cases are excluded.

## Projected-coordinate capacity contradiction

A surjective homomorphism G->Fp has fibers of size84/p. Since the initial
layout is a bijection, exactly84/p initial tokens must receive each
projected coordinate. The target equations instead force these numbers
of distinct tokens to have an identical projected coordinate:

| Payload raw offset | Three words | With stutter | Capacities at p2/p3/p7 |
|---|---:|---:|---|
| 0 | 65 | 66 | 42 / 28 / 12 |
| 1 | 66 | 67 | 42 / 28 / 12 |
| 2 | 66 | 67 | 42 / 28 / 12 |

These are exact forced-equality classes, not fitted clusters or scores.
Every equality has an explicit modular row-combination certificate.
The matrices have rank72 with three words and73 with the stutter over
each tested prime2,3,7. No assignment enumeration or solver is involved.

The original preregistered test used abelian groups and their prime
projections. Subsequent integer certificate extraction, without new
hypotheses or refitting, also proves literal coordinate collisions in
that abelian scope: blank versus eye0 at offset0, eyes0/1 at offset1,
eyes0/6 at offset2. Those nonprojected integer identities are not applied
directly to nonabelian groups. The earlier blank-anchor-only extraction
is preserved separately; it found no blank collision for offset1, while
the subsequent all-pair extraction supplies the eyes0/1 collision.

## Why the modular proof covers every group of order84

This scope extension is recorded separately in NONABELIAN_PLAN.md after
the original abelian result. It uses the same matrices and certificates.

Every84-element group has a quotient C2 or C3. The number of Sylow7
subgroups divides12 and is1 modulo7, so it is1. Quotient by the normal
C7 subgroup, obtaining a group of order12. Its Sylow3 count is1 or4.
If1, quotient by that normal C3 gives an abelian group of order4, which
has a C2 quotient. If4, the four C3 subgroups account for eight distinct
nonidentity elements of order3. The three remaining nonidentity elements
must constitute the nonidentity part of any Sylow2 subgroup. Thus that
order4 subgroup is unique and normal, giving a C3 quotient.

Consequently either the p2 or p3 capacity bound is mandatory for any
84-element position group. The frozen target certificates violate both.
This mathematical quotient argument supplies the generality; two example
groups alone are not an enumeration or classification of all groups.

## Controls and independent verification

Eight fresh target-length sources use arbitrary layouts and37 nonzero
offsets on Z84 or Z42 x Z2, with copied inputs at the four corrected
windows. Four further fresh sources use nonabelian D42 (order84) with
reflection-parity quotient C2 or C7 x (F2^2 semidirect C3) with quotient
C3. Every generating projected layout satisfies the corresponding matrix
and its available residue capacity. A C3 condition is not demanded of
the dihedral examples, nor a C2 condition of the A4-product examples.
There is no unknown-key recovery or target fitting.

Each nonabelian multiplication table has identity, inverses, noncommuting
elements, a balanced quotient homomorphism, and all84^3 associative triples
checked. audit.py imports no producer. It independently realizes these
groups as concrete permutations, reconstructs their multiplication tables,
regenerates all12 sources through inverse tile positions, and checks all
12432 physical moves and exact source/input/key hashes.

For targets it reconstructs symbolic token trajectories with literal
swaps, rebuilds every matrix from the sole full corpus, independently
computes nullspaces, verifies1173 modular equality certificates and six
exact abelian integer collisions. No native solver or probabilistic
threshold is involved. The six target cases overlap and are not independent
replications; positive controls validate the equations, not significance.

All1036 data/corpus.json symbols retained. All targets/windows previously
exposed; no heldout prediction. Raw zero-based/header-inclusive/half-open
coordinates and named payload offsets are retained. Exact input/key/plan/
code bindings are in the receipts. Important SHA256 values:

- Original result.json:
  `8822fe0f99b7f6c7782f9bef40b9bc19b648a207c9f84c6968969c56275fe8fa`.
- Integer collisions:
  `a0cd9ee71e207e245b68177abfe173604eb140be9afe7194d41adb675f8b97be`.
- Nonabelian extension:
  `44f58bae73fabb8d3a06845e029b183a8d272262f966bea905858e6310071286`.
- Independent audit.py:
  `697c39b1c8513daed43838e475fe92ac520625b02f062fac4354310593214bd8`.

More coordinate-key or alphabet fitting cannot repair this regular-group
blank-swap model under the stated reset/input hypotheses. A revisit needs
a different move/output/reset interpretation or different word hypotheses;
the general Eyes puzzle remains unsolved.
