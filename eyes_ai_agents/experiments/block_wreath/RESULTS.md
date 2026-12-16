# N697: block-dependent action rejected natively on all83 labels

Native CP-SAT returns INFEASIBLE for the full83-label model with9blocks of9
and one separate2-label block. Large blocks may permute arbitrarily and each
may undergo its own independent internal permutation. Thus this tests a
strictly broader family than N696's independent row/column action. Both
fresh full-size controls recover valid partitions and complete83-point lifts.
No independently checked full-size UNSAT certificate was obtained, so this
is a calibrated native rejection, not a certified block-family exclusion.

## Concrete construction and tested scope

A reversible multihead construction can emit the card at an input-selected
unique reading position, then apply a fixed permutation respecting the block
system. Distinct heads permit unique decoding from a known state; updates
are invertible. Repeated input words give isomorphic outputs, with a common
block partition and block-dependent internal actions. This is a family of
constructions, not a fitted plaintext alphabet or recovered Noita algorithm.
Fixed-head emission from a single orbit is not assumed to reach both81and2
classes. Actual input operations, state histories and reading heads are unfit.

Relative-action model: classify all83 symbols into9classes ofEXACT9 and one
class ofEXACT2. For each of four maps, independently permute the9large classes
and fix the2-class setwise; within each source class permit any bijection.
This is S9 wr S9 on81, plus S2. A class assignment satisfying quotient equations
is sufficient for full action completion: fill unused within-class source and
target slots in sorted order. No independent second coordinate is required.

All four corrected trimmed equal-input hypotheses remain exact:
E2[40:71)~E2[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
Raw0-based/header-inclusive/half-open coordinates; full1036-symbol
data/corpus.json unchanged. Unlike N696's68-label necessary restriction, this
fit uses every raw partial-map edge, domain counts26/29/27/13. All observations
were exposed; equal-input interpretations remain hypotheses. No blind split,
meaning, language, key or full cipher history is established.

The68-label component cannot be the small auxiliary class. Large-class names
are broken by first use on that component; remaining labels and auxiliary pair
are not frozen. This is a lossless class-renaming gauge. There are1016variables
and1972constraints on the actual instance, including exact class capacities,
bijective quotient maps and observed-edge element equations.

ORTools9.15.6755,16workers,seed697,defaults,no hints,120second total phase cap.
Source697000/697001 recover in5.505/0.610seconds. Actual INFEASIBLE54.284seconds
(54.257native),search starts0.17seconds,reported1286148branches/567849conflicts.
Driver60.531seconds. The native result is terminal, not an UNKNOWN or timeout.

## Verification and remaining boundary

Eight tiny6-symbol fixtures check all10unordered2x3block partitions,80cases
total:4positive,4conjugated6cycle+transposition negatives generating S6. Native
decisions match finite oracles. Fresh sources have random83-label charts,
random block-dependent primary actions and a3cycle-block stutter with a local
internal3cycle;10fixed labels plus a two-edge trajectory and another move.

Independent standard-library audit regenerates both RNG sources, checks known
truths, all returned class counts and first-use gauges, quotient permutations,
and every observed edge under completed full actions. It independently checks
the sorted within-class completion rule. Eight83-point control permutations
and eight6-point tiny permutations replay,16full permutations total. It also
recomputes all raw target maps, logs/status/worker flags, hashes and finite
tiny partition oracles. Audit PASS; independent_unsat_proof=false.

Post-evaluation scope diagnostic: edges outside the68-label component are
only map1:50->71 and stutter:14->14,48->48. These are INCLUDED in this test.
They do not imply an auxiliary pair by themselves. We have not separately
tested whether a68-only partition survives with thirteen unused large slots;
do not conflate that weaker problem with this full83-label rejection.

- Result SHA-256: `7536b8173023bae6a7293be0a8c818804f3bd59795690a6451270b148fd4914b`.
- Auditor SHA-256: `3282adb690ab05119703bf06a221277688971d7acb1922edda15f15354be7d22`.
- Actual model text SHA-256: `f937db8a5d9c347e32db4c049450287f4505da270da371c6b41510d281ea2c3f`.
- Actual log SHA-256: `cec4fa0801f36408d51e4894cec346de26091c9ae69b982c6b798c9661b85708`.

Every returned partition+quotient+completed-action witness has its own hash;
exact corpus/plan/source/producer hashes are in result.json. Commands: run.py
with pinnedORTools9.15.6755, then standard-library audit.py, uv/Python -B.

This result is scoped to9x9plus2 and these four equal-input hypotheses. It
does not reject other block sizes, coordinate-swapping actions with different
invariants, state-dependent updates, nonuniform output coding, or generalXGAK.
Further work needs a distinct identifying question or independent proof,
not more time on the already terminal model or a fitted witness as plaintext.
