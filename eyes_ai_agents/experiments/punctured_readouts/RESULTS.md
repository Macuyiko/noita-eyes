# Fixed one-hole84-combination readouts: conditional exclusion

Under the three main corrected repeated-input-word hypotheses, the observed
partial renamings connect68 eyes. No tested84-combination geometry with
one fixed unavailable combination has a visible-action orbit that large.
This excludes the precisely defined families below, independently of the
numeric eye chart, input alphabet, initial state or stutter hypothesis.
It does not exclude moving holes, skipped outputs, coordinate mixing,
aliasing, or arbitrary hidden-state ciphers.

## Families and orbit capacities

Exactly83 symbols label83 of84 nominal combinations bijectively. One
shared combination is unavailable and must be preserved by all relative
visible actions. This global visible-action assumption is material; it
does not follow merely from a finite observed ciphertext isomorph.

First family: a Cartesian product of at least two coordinate alphabets,
each size>=2, with product84. Actions independently permute each
coordinate and may exchange equal-sized axes. The omitted cell can be
named the all-zero tuple without loss of generality. Its stabilizer
preserves whether each coordinate is zero. Equal axes can exchange these
statuses. Full-group orbit maxima, enumerating every factorization, are:

| Dimensions | Maximum available orbit |
|---|---:|
|2 x2 x3 x7|24|
|2 x2 x21|40|
|2 x3 x14|26|
|2 x6 x7|30|
|2 x42|41|
|3 x4 x7|36|
|3 x28|54|
|4 x21|60|
|6 x14|65|
|7 x12|66|

For a rectangle r x c, the three non-hole orbits have sizes r-1, c-1,
and(r-1)(c-1). In higher dimensions, a group of m equal axes of size d
with exactly k nonzero coordinates contributes C(m,k)*(d-1)^k; multiply
over distinct axis sizes. The largest possible capacity is66, below68.
Any subgroup of these full stabilizers has no larger orbit.

Second family: all C(9,3)=84 unordered triples of nine identities, with
one triple unavailable. Identity permutations preserving that triple
act separately on its three members and the other six. Available triples
split by intersection size with the omitted triple into orbits18,45,20.
The largest45 is below68. The complementary six-subset representation
is equivalent. No claim is made for other triple charts or output rules.

## Ciphertext premise and exact scope

The68-eye component uses these plaintext-word hypotheses:

* E2[39:71) ~ E2[74:106), input offsets1..31.
* E4[57:90) ~ E5[58:91), input offsets1..32.
* E4[68:102) ~ W4[71:105), input offsets1..33.

The first cell of each window is excluded from the input alignment. These
are hypotheses, not deductions from equality patterns. Edges of the raw
relative maps must stay within a single orbit under the model. Their
connected68-label component therefore cannot fit an orbit of size<=66.
A67-edge raw-coordinate spanning tree is saved in result.json (mask7).
The stutter E1/W1 window is unnecessary. All15 nonempty subsets of the
four registered hypotheses were recorded; none omitting a main window
has a component larger than66, so no weaker rectangle conclusion is
claimed from this component-capacity certificate.

All1036 symbols of data/corpus.json are retained and previously exposed.
Coordinates are zero-based/header-inclusive, with half-open intervals.
No key fitting, language search, prediction, statistical significance,
input-alphabet restriction or common initial state is used. A single
84-valued coordinate with one unavailable value is outside the product
family: it can freely permute83 values and is not excluded here.

## Verification

The producer builds full stabilizer generators explicitly and enumerates
their orbits on each84-state geometry. The independent audit imports no
producer/helper, enumerates factorization coverage via divisor multisets,
computes capacities by the independent support-count formula, and checks
all partial-map components and401 raw spanning-tree edges across15 subsets.
Fourteen small Cartesian geometries agree with exhaustive coordinate and
axis permutations; all4320 stabilizer identity permutations independently
give the triple orbits. The full66-point7x12 orbit passes the boundary
capacity check, while a67-vertex chain fails it. These are exact deduction
checks, not blind key recoveries or independent statistical controls.

This is a conditional exclusion of simple fixed-hole readouts, not a
decryption or a general exclusion of tables, card constructions or XGAK.
No historical mechanism, key, plaintext or language is established.

Commands:

```text
uv.exe run --no-project python -B experiments/punctured_readouts/run.py
uv.exe run --no-project python -B experiments/punctured_readouts/audit.py
```

Exact corpus, plan and producer hashes are in result.json. There is no
fitted input/key to hash. Receipt SHA256:
a5f8dfe0670e5cc8f29b112e5a7e5fb326f68e7da826311088e1139537d111d3.
Independent audit SHA256:
a795a45ccab6cffd8e160116b3aa77e0fcf14c409d5b8d7f451c5d5c78caefcd.
