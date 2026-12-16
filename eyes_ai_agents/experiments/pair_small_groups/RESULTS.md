# Thirteen-card pair readout needs A13 or S13 under the main hypotheses

Within N612's thirteen-card unordered-pair representation, the four
corrected trimmed word hypotheses force the vertex group to contain A13.
The six affine transitive types and the projective PSL(3,3) type are
excluded. This does not recover an eye-to-pair chart, a full compatible
history, input mapping or plaintext. It does not exclude the pair family.

The model has78 distinctly labeled unordered pairs of13 identities and
five other eyes forming a separately preserved class. Every relative map
is induced by a vertex permutation from one common group. A common initial
state, or starts in the same group orbit, is needed for that restriction.
Arbitrarily unrelated initial layouts are outside this conclusion.

## Raw-data certificate and transitivity

The main maps use only offsets1..length-1 within
E2[39:71]~E2[74:106], E4[57:90]~E5[58:91],
E4[68:102]~W4[71:105], E1[33:50]~W1[33:50]. Their
input-word interpretation is a hypothesis, not a ciphertext observation.

They connect68 eyes into one relative-action orbit, too large for the
five-eye auxiliary class, so those eyes must represent pairs. If the
13-point group were intransitive, a pair orbit inside one vertex orbit
would have size at most C(12,2)=66. A pair crossing two vertex orbits
would have size at most6*7=42. Thus68 forces vertex transitivity.
All100 nontrivial integer partitions of13 verify this capacity bound.

The trimmed stutter fixes eight eyes in that component:
{13,19,21,42,44,47,49,70}, and has51->26->20. Therefore its induced
pair permutation is noninvolutive and fixes at least eight unordered pairs.
Both properties matter: a projective involution alone can fix many pairs,
but cannot realize the three-distinct-point chain.

## Finite small-group exclusion and external classification premise

The [primary degree13 group table](https://galoisdb.math.uni-paderborn.de/groups?deg=13&sort=name)
lists nine transitive permutation groups: six affine types, PSL(3,3), A13
and S13. The [GAP catalog generator file](https://github.com/hulpke/transgrp/blob/0e16fb30ac87b9a992fc7065540babe9f145e629/data/trans13.grp)
is pinned at commit0e16fb30ac87b9a992fc7065540babe9f145e629. It is parsed
as data; no downloaded code or instructions are executed. Completeness
of the transitive-group classification is an external mathematical
premise, not a theorem independently re-proved here.

| Catalog types | Group orders | Maximum fixed pairs for a noninvolution |
|---|---|---:|
| 13T1..13T6, affine |13,26,39,52,78,156|0|
| 13T7, PSL(3,3) |5616|6|
| 13T8, A13 |3113510400|not excluded|
| 13T9, S13 |6227020800|not excluded|

All5980 elements of the first seven groups are enumerated from catalog
generators. Literal induced permutations of all78 pairs give the bounds.
The independent checker confirms them through vertex cycle types: a
permutation fixes C(f,2)+t unordered pairs, where f is its number of fixed
vertices and t its number of two-cycles. An independent enumeration of
all5616 determinant-one3x3 matrices overF3, acting on13 projective points,
reproduces the PSL(3,3) cycle inventory and maximum6.

Consequently only A13 and S13 remain in the complete catalog. If these
relative changes come from common-start histories of the cipher's fixed
vertex shuffles, the shuffle group also contains A13. This is a large
group order, not evidence that a short update rule is impossible: a few
three-cycles can generate A13. The earlier N612-N615 failed endpoint/
graph recovery gates remain unchanged; no actual pair embedding is
supplied by this deduction.

## A concrete short rule remains available

PIVOT_CONSTRUCTION.md and pivot.py give a reversible illustrative rule:
read an unordered pair from two nonpivot positions and cycle those two
cards through a common pivot. The emitted pair then has a member in the
unread pivot, preventing its immediate repetition on the next pair input.
Repeated input words guarantee isomorphic output. All common-pivot
three-cycles generate A13, so this rule lies on the allowed side of the
group restriction despite its short description.

The prototype adds five static auxiliary inputs, which can repeat their
own eyes on consecutive identical auxiliary inputs. It therefore does
not guarantee universal no-doubles across all inputs. Tests use500
unconditioned inputs under16 random charts and two initial states each:
16000 forward inverse-read/backward-state/isomorphism checks. Nine
auxiliary doubles occur in the first traces; no pair-branch double occurs.
The independent audit reproduces every output through identity-to-position
maps and a triangular pair-rank formula. These are post-result known-key
mechanics checks, not target recovery or independently selected predictions.

For this static-auxiliary prototype the possible auxiliary labels under
the maps are exactly
{1,2,14,27,28,32,35,36,39,48,52,58,82}. No five are selected as actual
auxiliaries. CHART_PLAN.md separately tests a packed numeric chart with
78 pair indices and five remaining auxiliary indices under all6806 affine
mod83 eye relabelings. None qualifies. The independent checker confirms
that the candidate set contains no five-term arithmetic progression;
a supplied positive chart exercises the retaining branch. This excludes
only that packed affine encoding, not arbitrary keyed pair labels.

## Verification and scope

audit.py imports no producer. It rebuilds raw maps/component/fixed labels,
independently checks small generator closures, all156 affine permutations,
projective matrices, cycle inventories, the intransitive bound, an A13
three-cycle boundary with45 fixed pairs, prototype traces and chart test.
The boundary is not an embedding of all actual maps. There is no native
solver, target fitting, language scoring or statistical inference.

The sole full1036-symbol corpus is data/corpus.json. All data/windows
previously exposed; raw coordinates zero-based/header-inclusive/half-open.
No heldout forecast or historical mechanism claim. Exact input, catalog,
plan, code and prototype-key hashes are retained. Important bindings:

- result.json:
  `d4cf8cfd3294bc330aa0c5966998ae3da246e484baef645036aa6a90252b24a7`.
- audit.py:
  `40d97e0a18f6cf43f10cb8569432b0ecf8cdd0d95280296a4f5d1ab58f069601`.
- pivot.json:
  `3da31d7ada94bd93de7d3427a9029ba7042129fc80523ed0f38365044168ae40`.
- chart.json:
  `86695a2e64788a27a6f26e55869636feefbcdf046a2e3a35a3a1e53034a6f91e`.

A revisit needs identifying pair-chart/history inference or new mechanism
evidence. Neither billions of group elements nor a working toy encoder is
an Eyes solution, and no further unchanged endpoint search is justified.
