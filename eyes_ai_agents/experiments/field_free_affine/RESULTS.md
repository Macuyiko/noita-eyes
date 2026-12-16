# No two-point affine falsifier along any fully observed word

**The arbitrary-field affine-extension question remains unresolved by these
methods.** No key, plaintext or broader affine compatibility is established.
The tested maps are H3/H5/H1only, not H2or stutter, from the full1036solecorpus.
Coordinates zero-based/header-inclusive/half-open; all data previously exposed.

An affine map over a field is determined by its values on two distinct points.
Two word maps agreeing on two distinct observed inputs but disagreeing on a
third would therefore contradict any common scalar-affine representation,
regardless of field size or characteristic. This assumes all observed labels
are distinct field points; exceptional markers/infinity points are not included.

## Bounded test

All23437freely reduced words through length6were enumerated, using only known
raw paths and stopping at every unknown edge. There are309distinct observed
partial maps with at least3domain points. No pair gives two agreements plus a
disagreement. Result UNKNOWN, unchanged by the later method. N02tested different
maps and a shorter budget; its record is not overwritten.

## Complete finite observed-path test

An ordered triple of distinct labels moves simultaneously under a generator
only where all3raw edges are known. Add inverse edges as well. Two connected
triple vertices(a,b,c),(a,b,d),c!=d, would yield a word fixing the first two
labels but moving the third. Conversely any two fully known word paths supplying
the falsifier give such a connection, by following one backwards and the other
forwards. This decides the particular observed-path falsifier at ANYword length,
not the complete affine-extension problem.

The actual H3/H5/H1graph has71250active vertices,41130generator edges and30120
components, largest size10. It is a forest, and no component has a repeated
first-two-coordinate projection with different third coordinates. Isolated
triples need not be allocated. Hence no fully observed word of any length
produces this falsifier. Continuing word-length enumeration on these unchanged
maps cannot improve it. Unknown intermediate points/global algebraic identities
remain outside this observed-path decision; N791's F83exclusion still stands.

The H3/H5pair control also gives no certificate, consistent with N791's complete
affine chart. Four full true affine controls overF11/F13/F17/F19 and four sparse
F83controls remain unexcluded. Four easy corruption controls (copyAintoC, then
swap two output images) produce valid certificates. These are algebraic
calibration, not matched statistical nulls or significance evidence.

check.py imports no producer. It independently enumerates all bounded words
and compares all partial-map pairs without the producer's agreement index,
then uses union-find rather than BFS to check the complete actual triple graph
and its first-two-coordinate uniqueness. It checks all source affine rows and
all negative word/tuple certificates. Audit PASS. All code/input/source-action/
result/checker hashes retained; no historical key, language or forecast claim.

The separate symbolic and finite-closed-carrier analysis is in N793. Any
conclusion there must not be credited to either no-certificate result here.
