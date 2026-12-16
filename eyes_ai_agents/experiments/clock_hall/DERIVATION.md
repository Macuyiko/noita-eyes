# N61 — exact necessary constraints, not an independent-key approximation

Assume ONE83-position wheel qand ONEphase K[t]shared by every panel at positiont:
(q(c_m[t])+K[t])mod83in[0:30). This is an unproved mechanism hypothesis.
No plaintext-language, shared-word or alignment assumption is used.

## Co-column graph and closed-neighborhood capacities

Every training column occupies a common cyclic interval of30positions. Two
labels observed in that column consequently have circular distance at most29.
Join those distinct labels by an edge. The CLOSEDneighborhood N[u]contains u
and every co-column neighbor, so q(N[u])lies within B(q(u),29), a59-position
circular ball. Therefore:

```text
|N[u]| <= 59
|N[u] intersect N[v]| <= |B(q(u),29) intersect B(q(v),29)|.
```

The second bound uses DISTINCTraw labels, not edge multiplicities or independent
statistical replications. Injectivity of qallots each shared neighbor a different
slot in the ball intersection. It applies to nonadjacent u/vtoo. For distance
d=0..41, the83-circle intersection capacity is max(59-d,35); the implementation
enumerates exact finite sets rather than relying on that simplified formula.
An actual graph edge additionally requires d<=29; distinct labels forbid d0.

These conditions define D[u,v], possible modular displacements from q(u)to q(v).
They are symmetric under reflection; D[u,u]={0}. Passing them does NOTconstruct
an embedding. A co-column clique can wrap around the circle without fitting a
single30window, so pairwise distance conditions alone are not sufficient.

## Two anchors and literal column projections

Normalize q(root)=0. For another labelvpin q(v)=d. Each labelxmust satisfy

```text
q(x) in D[root,x] intersect (d + D[v,x]) mod83.
```

If a training column contains BOTHanchors, its shared phase must obey
K<30and(d+K)mod83<30. Every other x in that column must lie in

```text
U_d = {p: there exists K with K<30, (d+K)mod83<30, (p+K)mod83<30}.
```

Intersect each such x's domain with U_d. The producer computes the same set as
the union of length30cyclic windows containing0andd; the checker enumerates
literal q+Kphases. One-anchor columns only imply the corresponding radius29
ball, already imposed by graph edges. Unanchored columns and pairs of unanchored
labels are otherwise ignored. This omission is why the test is a RELAXATION.

## Hall's theorem and finite certificates

All83labels, observed or not, must use distinct coordinates. Build a bipartite
graph with labels on the left and allowed coordinates on the right. A perfect
matching is necessary. On failure, a Hall set Soflabels with

```text
|union_(x in S)domain(x)| < |S|
```

is an exact certificate: no bijective qcan satisfy this anchor case. Checking
the explicit set/union/cardinality needs no trust in a matching optimizer. On
success, check all83assigned positions and every domain membership. That
matching is a witness for the RELAXATIONONLY, not the original clock cipher.

The finite augmenting implementation orders labels by domain size/numeric tie,
inspects lowest unvisited coordinates first, and reports the alternating search
sets at the first failed augmentation. Each augmentation visits each right
position at most once. Visit counters are instrumented and checked arithmetically
and against n^2bounds; the independent audit does not claim to replay every
internal augmentation operation. Every saved matching/Hall witness is checked.

## Rotation/reflection and the quantifier boundary

Rotation q'=q-q(root)can be absorbed into K. Reflection is also a structural
symmetry: q'=-qandK'=29-Ksends a positionpinto29-p, still in[0:30).
Thus for a PARTICULARv, a valid key has an equivalent representative with
q(root)=0and q(v)in1..41. All41cases can be excluded by static/Hall certificates
to exclude the whole bounded family. This is a proof, not failed optimization.

Different vmight require DIFFERENTreflections. The algorithm never assumes one
global orientation makes all labels positive and never combines case witnesses
into a key. Logically, valid global embedding implies for EVERYvthere EXISTS
a surviving anchor case; the converse is false. In particular,

```text
for every v, some relaxation matching survives
```

does not identify one q, one set of phases, a compatible full cipher or letters.
This remains UNKNOWN_SURVIVES_HALLregardless of the matching witnesses' scores
or apparent coordinate coverage. The phases outside training are still arbitrary.

## Bounds, gates and evidential scope

The4000call budget is checked BEFOREeach matching call, not requested from a
native solver. There are at most82*41=3362anchor cases at degree83, so it bounds
all full datasets without a timeout/conflict-limit interpretation. Static cases
are not calls but remain explicitly recorded. A deliberately smaller exhausted
budget yields UNKNOWN_BUDGETunless a completed earlier anchor certificate
already gives an exact exclusion. No partial unsuccessful search is an exclusion.

Tiny complete q/phase oracles and arbitrary-domain complete matching oracles
check soundness. Supplied-key full-size positives must retain every true
rotation/reflection-gauge assignment. They validate necessary proof machinery,
not unknown-key recovery or plaintext. No recovery success is inferred from
their known keys or matching witnesses.

All actual constraints use only688prefix cells of the1036canonical corpus.
348suffix cells remain unused by this test, but were historically exposed.
The16context/count-preserving controls get exactly the same root rule, one-pass
constraints and matching budget. Exclusion of controls as well as Noita is not
positive evidence for a different mechanism. Raw relabeling transports the
arbitrary qand is an invariance, not an independent null replication.

Rejecting this fixed contiguous<=30synchronous family would not reject arbitrary
clock alphabets, panel phases, feedback mechanisms, noncontiguous homophonic
supports or changing reading orders. Surviving it establishes even less. The
actual complete mechanism/key/meaning/distinguishing validation remain required.
