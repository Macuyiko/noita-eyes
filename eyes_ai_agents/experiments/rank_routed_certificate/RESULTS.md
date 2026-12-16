# N661: certified exact-rank contradiction for odd-rank transfers

**Exact conditional exclusion, independently checked without a native solver.**
The odd-rank two-pile rule cannot satisfy even the first two primary
repeated-input hypotheses with a shared initial card-to-pile partition.
This holds for retained starts raw0, raw1 or raw2, arbitrary initial orders
(including independent orders by panel), arbitrary valid ranks and no input
alphabet cap. The cipher remains unsolved; the word hypotheses are not facts.

The rule is input(b,r): emit the card at zero-based rank r in pile b and
insert it at the front of pile b XOR(r mod2). Only the emitted card moves.
The certified word hypotheses are offsets1 onward in:

- H1: E2[39:71)~E2[74:106).
- H2: E4[57:90)~E5[58:91).

The original experiment also assumed H3 E4[68:102)~W4[71:105); inspection
and independent translation of the actual proof show H3 is unused. No extra
stutter, Caboose, language or numeric key assumption occurs. Coordinates are
raw zero-based, header-inclusive and half-open. For starts1/2, membership is
initialized at that retained start and the omitted prefix is external.

## The short final contradiction

Write x[c] for card c's initial pile bit and z[t] for the post-output pile
of the card emitted at E2 raw t. The independent verifier checks22 derived
equal/opposite bit relations, then the exact rank equality at E2 raw47/82
reduces to:

```text
P - x[45] - x[47] - 26*x[22] = -3
```

Here P is the sum of these22 binary variables:

```text
x[21], x[54], x[60],
z[9], z[11], z[40], z[41], z[42], z[46], z[48],
z[51], z[52], z[54], z[55], z[62], z[64], z[66],
z[68], z[69], z[70], z[71], z[72].
```

If x[22]=0, the left side is at least-2 and cannot be-3. If x[22]=1,
the equation requires P-x[45]-x[47]=23, but its maximum is22. Equivalently,
after centering bits as signs, one coefficient has magnitude26 while all
others have total magnitude24. No assignment exists.

This is not a native INFEASIBLE status or timeout: it is a literal integer
contradiction whose premises and every derived relation are checked directly
against data/corpus.json.

## Where the premises come from

Let a repeated card's pre-output pile be b and let S be the distinct cards
emitted since its previous appearance. Every output inserts at a front, so
its rank is exactly the number of S cards that currently share its pile.
For binary bits, same-pile indicators equal1 XOR the two bits. Together with
odd-rank routing this gives the repeat-routing XOR equations from N658.

For two assumed equal inputs, both pre-output and post-output pile bits must
agree. If both cards have appeared before, with recency sets S,T, put
d=|S|-|T|. Equality of their full integer ranks also requires:

```text
sum(current pile bits over S) - sum(current pile bits over T) + d*b = d.
```

This follows by checking b0/b1: rank is either set size minus the bit sum,
or the bit sum itself. It is stronger than the parity consequence tested in
N658. The final proof needs only one such equation: H1's aligned E2 raw47/82,
eyes64/57 with previous appearances raw33/34 and recency-set sizes12/38.

The reduced proof uses59 original XOR rows:29 repeat-routing equations,
17 equal-post bits and13 equal-pre bits. They imply the following22 relations.
An equality of the form A XOR B=1 means opposite pile bits, not different
plaintext. Every row is supplied as an explicit XOR combination of those
source equations in reduced_certificate.json.

| A | B | A XOR B |
|---|---|---:|
|x[22]|z[33]|1|
|x[22]|z[34]|1|
|x[22]|z[36]|0|
|x[45]|z[39]|0|
|x[54]|z[50]|0|
|z[46]|z[53]|0|
|x[21]|z[56]|0|
|z[8]|z[58]|1|
|x[45]|z[59]|1|
|z[8]|z[60]|0|
|x[47]|z[63]|1|
|z[11]|z[65]|0|
|x[60]|z[67]|0|
|z[9]|z[73]|0|
|x[45]|z[74]|0|
|z[40]|z[75]|0|
|z[41]|z[76]|0|
|z[42]|z[77]|0|
|x[47]|z[78]|1|
|x[47]|z[79]|0|
|z[45]|z[80]|0|
|z[46]|z[81]|0|

All z variables in this table are E2 post-output pile bits. Source XOR rows
may involve H2's E4/E5 histories as well as H1's E2 history. They are rebuilt
from raw recency slices; no guessed plaintext letter or initial key appears.

## Method, budget and proof reduction

The registered recognizer combines full XOR elimination with sound integer
sign-bound propagation. It permits at most20 rounds and the original integer
equations plus all pairwise sums/differences, no branching. A dominant centered
coefficient proves contradiction; exact saturation permits bit aliases.
The original target run found UNSAT in round1, with666 XOR equations,
38 integer equalities and1,444 registered integer combinations available.
It derived222 XOR aliases, no integer aliases, and contradicted the FIRST
original integer equation. No pairwise integer combination was actually
needed; no broader budget was added after evaluation.

For readability, a separate post-proof transformation retained only the22
aliases needed by that equation. It did not change the model or discover a
different fit; independent proof replay verifies the smaller certificate.

SCOPE_CHECK.md was written before testing certificate reuse. The same22
relations and59 source equations are translated by semantic variable names
to the H1/H2-only models for starts0/1/2. No substitute aliases or new proof
search were allowed. All three translations verify. The original full native
runs were raw0 only; the other framings are now covered by these direct
certificates, not new native statuses. They are related scopes, not independent
statistical replications.

## Calibration and independent audit

Before target evaluation,644 exhaustive small coefficient cases validate the
dominance/saturation rules. Sixty-four fixed small mixed XOR/integer systems
are compared with full Boolean enumeration;57 have verified UNSAT proofs.
The recognizer is incomplete, so STALLED/LIMIT cannot mean satisfiable or
excluded. Twenty-four previously exposed N658 sources retain their literal
true bank trajectories under every original and derived equation. Their
external prefixes are explicitly removed and word coordinates converted for
that check. These are invariant controls, not fresh recovery or significance.

The independent audit imports no producer. It reconstructs parity equations
with the previously independent same-pile indicator implementation, rebuilds
integer recency equations directly, and checks every proof step. XOR aliases
must equal an exact combination of earlier rows. Integer rules are checked
after explicit equal/opposite substitution using a different flat equivalence
representation. The final magnitude26>24 contradiction and all three translated
H1/H2-only certificates pass. The audit uses only Python's standard library.
No native SAT/CP solver is invoked to verify the exclusion.

## What is and is not excluded

This independently certifies the precise odd-rank physical scope underlying
N659/N660, and does so with fewer word premises and no first-appearance bounds
or alphabet cap. The historical native records remain unchanged.

It does not establish H1/H2 as true plaintext, identify which would fail under
this rule, or exclude XGAK in general. Even-rank routing, other input-dependent
destinations, other-card movements, different initial memberships or readouts
remain outside this proof. There is no plaintext, historical key, language,
prediction or statistical significance claim. All target data were exposed.

Reproduction:

```text
uv.exe run --no-project --with ortools==9.15.6755 python -B experiments/rank_routed_certificate/run.py
uv.exe run --no-project python -B experiments/rank_routed_certificate/reduce_certificate.py
uv.exe run --no-project python -B experiments/rank_routed_certificate/scope_check.py
uv.exe run --no-project python -B experiments/rank_routed_certificate/audit.py
```

Original receipt SHA256:
a3893c6ad8d14df227dd69b047078f2ea1acdf8070ac3f365b59a46c013e2789.
Reduced certificate SHA256:
24b7b94ab3e6a6074526dd457a7cb931bf2c743b6769e6cb38cd4c97453ca714.
Translated scope certificates SHA256:
a59306035f8a437f6f548aacb8b6f7002604721929f6e4b337c4d7cf2b073198.
Independent audit SHA256:
f82c1726766926987143d771f3eb46ffa07a92e6317e52705942cab63a8b2fcf.
Corpus, source/control, encoder, proof/code/plan and reduction/scope hashes
are recorded in the JSON artifacts.
