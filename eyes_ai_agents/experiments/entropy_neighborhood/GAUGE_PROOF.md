# What the N37neighborhood does — and does not — change

Let p=83, q be a bijection from raw labels to F_p, and previous raw label reset
to0in every panel. The decoded increment on edge x->y is q(y)-q(x). For any
affine coordinate change A(z)=a*z+b with a!=0, the increment becomes
a*(q(y)-q(x)). Thus Apermutes histogram bins, preserving the support size and
the exact product P(q)=prod(n_d**n_d), with0^0taken as1.

The model's raw reset label stays0. This affine coordinate change works even
for first-symbol edges; it is not a raw-label permutation moving the reset.
All actual raw renamings used to prove invariance in N36fixed raw0explicitly.

## Unique normalized representative

Since qis bijective, q(1)-q(0)!=0. The UNIQUEaffine change giving positions
q(0)=0,q(1)=1is

```text
A_q(z)=(z-q(0))*inverse(q(1)-q(0)) mod83.
```

Consequently gauge fixing does NOTremove a possible underlying affine-equivalent
key. There are83!/(83*82)=81!normalized representatives, exactly allpermutations
of positions2..82with the first two fixed.

## Two move neighborhoods on the SAMEkey space

N36swaps q(a),q(b)for raw labels a,b in2..82. These3,240moves preserve the
normalized coordinates without further normalization. They connect the whole
81!representative space: any permutation of those81positions can be decomposed
into transpositions. No claim that N36made true keys unreachable is justified.

The natural quotient move instead swapsANYtwo raw labels in0..82, then
renormalizes. It is well-defined on affine key classes: if q'=Aoq, then
q'oT=AoqoTfor a raw transposition T, and canonical normalization of both gives
the same representative. It has3,403candidate moves, including163touching
raw0or1. Those additional moves may be long sequences in N36's restricted
move graph. This is a neighborhood/path issue, not a larger hypothesis space,
new cipher model or an error in the affine gauge itself.

## Distinct quotient neighbors at83

Suppose different transpositions T,Ugave the same normalized key. Then for
some affine B, q o T=B o q o U, so q o T o U o inverse(q)=B. The product T o U
moves at most4raw labels and therefore fixes at least79points. Conjugation
preserves the number of fixed points. A NONIDENTITYaffine map on F_83has at
most1fixed point: solve (a-1)*x=-b; if a=1,b!=0there are none. Therefore Bis
identity and T=U, a contradiction.

Likewise a single transposition fixes81points, so it cannot be affine and
none of these canonical neighbors equals the base key. Hence all3,403moves
are distinct at83, split3,240/163between the two classes. The implementation
and independent checker also verify this by explicit canonical-key sets.

This proof should NOTbe extended unchanged to degree5. A product of two
disjoint transpositions can fix only1point there, which is compatible with a
nonidentity affine action. The tiny audit explicitly retains these duplicated
canonical neighbors instead of treating them as independent states.

## Exact local classification

For each frozen key and move, compute the complete training histogram. Since
S(q)=log(P(q))and log is strictly increasing, comparing the positive integers
P(q')andP(q)is an exact comparison of the stated entropy objective, including
ties. No floating tolerance chooses better/equal/worse. Nat displays obtained
by taking logs of those integers are only approximate descriptions.

All neighbors with P(q')<=P(q)certify ONLYa weak single-transposition local
maximum. If every inequality is strict, it is a strict maximum in that one
neighborhood. Neither proves global optimality or a minimal escape barrier.
Equal-score moves can permit a path along a plateau; other multi-label moves
may also escape. An improving neighbor would show only that this point is not
locally maximal, not that adopting it recovers a meaningful/historical key.

N36's selected keys violate the26increment cap, so these statements concern
its unconstrained entropy objective over permutations, NOTthe feasible-key
neighborhood of26character deterministic autokey. The known true keys serve as
frozen controls, not an oracle for new starts or selected replacements.

N37does not update a single N36key, evaluate suffix improvements, run an
optimizer or fit Noita. Whatever its result, N36's original recovery gate
remains failed and the complete Noita solving objective remains unfulfilled.
