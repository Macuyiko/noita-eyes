# The three local maps are not fixed affine mixtures of eye coordinates

All three primary observed isomorph maps fail to be a single affine map
`y=A*x+b` over the three-coordinate space F5^3, under **every shared assignment
of the five eye directions to field values**. Each failure already has a
certificate using at most the first five aligned pairs. No language, input
alphabet size, key or plaintext equality is assumed in this geometric test.

| Correspondence | Raw windows | Normalized charts | Prefix result |
|---|---|---:|---|
| H1 | E2[39:71] to E2[74:106] | 6 | all inconsistent |
| H2 | E4[57:90] to E5[58:91] | 6 | all inconsistent |
| H3 | E4[68:102] to W4[71:105] | 6 | all inconsistent |

This reopens the coordinate-coupling possibility explicitly left outside
N246's independent-eye relabeling test. An affine mixture can change Hamming
distance, so N246's two-point distance contradiction was not inherited as an
answer for this different model. The new result instead uses exact modular
linear-dependence witnesses from source coordinates.

## What was tested

Decode raw values into their canonical base5 eye triples. Apply one shared
bijection phi from the five direction labels to F5 on every coordinate and
both sides. Permit arbitrary invertible3x3A and translation b, so coordinates
can mix. The class absorbs source/destination coordinate permutations.

All120phi charts are covered by six normalized representatives phi(0)=0 and
phi(1)=1: postcomposing with an invertible scalar affine field relabeling
normalizes any phi and conjugates affine maps to affine maps. This is a
mathematical gauge, **not** a claim that the centered eye is intrinsically
arithmetic zero. The checker goes further: it transports and directly
verifies each certificate numerically in all120original charts, giving
360chart/map checks. These are equivalent cases, not independent replications.

The fit uses only the first16pairs per window. Any unique nonsingular map
would be frozen before predicting the remaining pairs; a rank-deficient fit
would remain UNKNOWN. All actual charts instead have exact prefix conflicts,
so no actual key or held-out forecast exists. The chosen16-pair prefix was
fixed before evaluation; the shorter five-pair witnesses were observed
afterward, not a changed training split.

## A concrete geometric witness

For H2 and chart phi=(0,1,4,2,3), relative pairs0/1/4 give:

| Relative pair | Source vector | Destination vector |
|---:|---|---|
| 0 | (1,0,0) | (1,0,1) |
| 1 | (1,4,2) | (0,1,2) |
| 4 | (1,3,4) | (0,1,4) |

Modulo5, source0+source4=2*source1: the middle point is a midpoint. The
destinations do not obey that relationship. Every affine map preserves it,
so no such map exists in this chart. Corresponding short relations reject
each of the other charts as well. The result stores every coefficient,
relative position, destination coordinate and nonzero residue; the checker
validates the identities without solving linear systems.

## Limits and calibration

The conclusion covers these **constant direct coordinate maps** only. It does
not exclude all Hill/affine ciphers: their relation between two passages may
change while processing, and plaintext equality for these isomorphs is not
established. Independent per-coordinate numeric charts, arbitrary125-symbol
substitution keys, nonlinear/time-varying actions, other window premises and
other tilings are outside scope. F5^3 has125points; the test does not require
the observed83-symbol subset to be invariant under a full map or identify a
125-character historical alphabet.

Before target evaluation, six fresh known affine permutations, one per chart,
were checked on the complete125-point grid. Each has83sampled source entries;
the explicit first four0/1/5/25 guarantee affine span, and eight later entries
repeat earlier ones. Every case gets the same six-chart/16-prefix-pair budget.
Each has exactly one prefix-compatible key, recovered exactly, and all67
frozen suffix pairs correct:402total predictions. Changing one held-out target
makes the unchanged prefix key fail. These are mechanics/recovery controls,
not a significance null or proof that Noita uses affine geometry.

The independent audit checks all125plant images are permutations, every
planted key/input hash, exact prefix matrices and frozen predictions, all
actual source windows and all modular certificates. Determinants use signed
permutation expansion, rather than the producer's formula; no elimination is
trusted. Post-target implementation edge guards verify consistent-rank-deficient
UNKNOWN, singular-unique rejection and empty-proof rejection. They do not
change the model, prefix, producer or recorded actual outcome.

All1036solecorpus cells are loaded/hash-checked; only the three named windows
constrain this subtest. All actual data previously exposed; no untouched target
or language fit. Raw coordinates are zero-based, header-inclusive, half-open.
Synthetic125-symbol fixtures never replace the83-symbol analysis corpus.
Exact corpus/code/protocol and planted key/input hashes are retained in the
result, with current checker/result hashes in audit.json.

```text
uv.exe run --no-project python -X utf8 -B experiments/quinary_affine_maps/check.py
```

Result SHA256 `6ecd87aa6d1145f005e53b701562a1bc5b43dc3af86f6e0924a1b147e9901267`.
No key, mechanism, language, plaintext or solution is recovered. Stop this
model rather than raising polynomial degree or fitting larger coordinate keys.
