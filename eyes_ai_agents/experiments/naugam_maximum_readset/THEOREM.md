# Maximum read-set normalization

Take83 positions modulo83, swap distanceD, right rotationS, fixed read setR.
An emitted card at h moves to h+t, t=(D+S)%83. Because every card is unique,
an immediate repeated output is possible iff h+t is another read position.
Therefore universal no-doubles is exactly R intersect(R+t)=empty, independent
of the root. With41 nonempty positions this forces t nonzero.

Since83 is prime, advancing by t traverses all positions. In this cycle, R is
an independent set. Put its41 elements in cyclic order. The gaps sum83 and
each is at least2; hence40 gaps equal2 and one equals3. Starting immediately
after the gap3, there is r with R={r+2jt: j=0..40}.

The affine index map f(x)=a(x-r), a=(2t)^(-1) modulo83, maps R to0..40,
and maps D,S to aD,aS. It maps t to42. Compose with reflection y->40-y,
which preserves0..40, to obtain transformed t=41.

Conjugacy is exact: relabel ROOT POSITIONS, not emitted card identities.
The transformed root puts the original card at x into slot f(x). Input h
becomes f(h); its emitted card is unchanged. The swap endpoints transform
to f(h),f(h)+aD and right rotation becomes right aS. Reflection changes both
signs. All full deck updates, complete output words, and deterministic inverse
decoding commute with this bijection. Common-root resets remain common.

Consequently every arbitrary41-position universally-no-double instance has
a contiguous-window representative with D'+S'=41. There are83 such offset
pairs before actual-data screening, including degenerate D'=0 or S'=0.
This explains why the74 canonical maximum-window survivors of N500 are enough
to represent this generalized maximum-read-set family after its necessary
screens. Merely surviving that screen proves neither a key nor real meaning.

Limit: smaller independent sets need not extend to maximum size. For t=1,
take37 cyclic gaps consisting of nine3s and twenty-eight2s. They sum83.
The resulting37-position read set is independent and MAXIMAL: every omitted
position neighbors a chosen position, so no position can be added. It cannot
be embedded in any41-position no-double read set with the same t. Affine
normalization therefore does not justify treating every37-input mechanism
as part of the41-input maximum-set family. No alphabet size is established
for the Eyes. These are model-conditional results, not observations of PT.
