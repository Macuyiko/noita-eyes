# Finite commuting extensions of partial bijections

Let a finite set V of distinct observed labels carry directed edges
`u --j--> v` for generators j=0,1,2. Ask whether there is an injection of V
into a finite set Omega and commuting permutations T0,T1,T2 of Omega
realizing every edge. Omega need not equal V; unused states and separate
orbits are allowed. This does not assert an encryption mechanism.

In each connected undirected observed component, choose a root and signed
edge paths. Let g_v in Z^3 be each path's generator-exponent sum. For every
observed edge define h_e=g_u+e_j-g_v. Let H be their integer span, separately
for each component.

## Necessity

Commutativity gives a Z^3 action. Every observed vertex is g_v applied to the
root. Each h_e fixes the root. The root stabilizer is a subgroup containing H;
because the action is abelian it fixes the root's entire orbit. If
g_u-g_v belongs to H, u and v must therefore be the same state. For distinct
observed labels this contradicts injectivity on ANY carrier size.

The integer certificate expands the two root paths and an integer combination
of cycle paths. Its formal edge boundary is e_u-e_v while each generator's
signed count is zero. This is an integer identity, not reduction modulo83 or
another selected modulus. All terms must reference actual observed edges.

## Sufficiency for abstract finite existence

If no distinct vertices have g_u-g_v in H, map each v to the distinct coset
g_v+H in G=Z^3/H. Coordinate translations realize all observed edges.
G is a finitely generated abelian group, hence isomorphic to a finite torsion
group times Z^d for d<=3. Keep the finite torsion part and reduce each free
coordinate modulo an integer larger than the maximum absolute free-coordinate
difference between the finitely many observed cosets. None of their nonzero
differences becomes zero, yielding a finite quotient that still embeds V.
Disjoint union over observed components gives the desired finite carrier and
three commuting permutations, with generator actions chosen independently on
the separate orbits. Thus adding unobserved states creates no other obstruction.

This proves EXISTENCE, not a minimum carrier, canonical hidden alphabet,
historical key, unique completion or readable plaintext. A written numeric
witness is a separate deliverable and is not implied to have been recovered.
Combining the different components' cycle lattices would wrongly impose a
common stabilizer and is not allowed in this model.

## Independent exact membership check

For integer row vectors in Z^3 of rational rank r, the gcd D of all r-by-r
minors is the index of their lattice in its saturated rational-span lattice.
A query v belongs exactly when adjoining v leaves both rank and D unchanged.
The checker computes rational rank and checks that every NEW rank-r minor
(those containing v) is divisible by D. Original minors already have gcd D;
this is equivalent to the unchanged-index condition. Rank0 is the zero lattice.
This route uses no producer Euclidean/Hermite reduction or its tree choice.

The positive tests recover these structural relations, not Noita keys. The
actual window maps remain ciphertext observations; their origin as constant
commuting actions is the hypothesis being tested. Even an exact exclusion of
that hypothesis does not prove plaintext equalities, a noncommuting historical
mechanism, or a solution of the full puzzle.
