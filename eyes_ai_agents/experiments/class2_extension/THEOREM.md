# Exact action-extension criterion

Let G consist of six coordinates over F5. Write elements (x,z), x in F5^3,
z in F5^3 indexed by 01,02,12, and multiply by
(x,z)(y,w)=(x+y,z+w+(x_i*y_j)_{i<j}). Bilinearity proves associativity.
Identity is zero; inverse is (-x,-z+(x_i*x_j)). Commutators are central and
(x,z)^5=(0,5z+10(x_i*x_j))=identity. The three x-unit vectors generate G:
their commutators generate its three independent central coordinates.

In any three-generated class<=2 exponent-five group, collect a word by moving
the three generators to fixed order. Each interchange creates a central
commutator; reduce the three generator powers and three commutator powers
modulo five. At most 5^6 normal forms remain. The displayed group realizes all
these forms, so it maps onto every such group by sending its generators to
the given generators. This supplies the universal action, even when the
permutation action is nonfaithful, nonregular or has many orbits.

Use right actions: a root path word q_v sends root to v. The loop word
q_u*g_j*q_v^-1 fixes the root for every edge u --j--> v. Their subgroup H
is therefore contained in its stabilizer. If q_u*q_v^-1 is in H, applying
that root loop and then q_v forces u=v. Distinct observed labels forbid this.
Do not take the NORMAL closure: stabilizers need not be normal.

Conversely if all q_v lie in distinct left cosets H*q_v, the right action of G
on H\G realizes every edge: H*q_u*g_j=H*q_v. It has at most 15,625 states.
Use a disjoint union of such actions for distinct observed components, rather
than sharing their stabilizers. Thus collision-free is sufficient as well as
necessary for a finite action in the specified group variety. Carrier size
need not equal 125, 83, or the number of observed vertices.

A saved collision certificate contains root-path signed generator words for
every node, source-indexed stabilizer loop words, and a signed product of
these loops equal to q_u*q_v^-1. It is a source-grounded group identity under
the frozen class/exponent premises, not a plaintext or historical-key claim.
Empty products and duplicate/identity loops are permitted; the implementation
retains the first source representative of each nonidentity loop value.

The independent coordinate chart is t_ij=z_ij-x_i*x_j/2. Its product is
t+t'+(x_i*y_j-x_j*y_i)/2. This chart is used only in the checker, with 1/2=3
in F5. It has the same free generators and provides a separate arithmetic
implementation of every action, stabilizer and certificate.
