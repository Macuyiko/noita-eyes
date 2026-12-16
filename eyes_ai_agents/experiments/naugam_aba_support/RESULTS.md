# Exact ABA head relation adds little narrowing to the current model

N832 examines the fixed Naugam model p83/D33/rightS8/K41, with an arbitrary
shared initial deck. It runs finite propagation, not an unknown-key solver.

For outputs A,B,A (A != B), write the three read positions as a,b,c. There are
exactly two possibilities, with arithmetic modulo83:

1. b=a+8 and c=a+16: the second swap returns the first card toward the read
   window. Bounds give a=0..24, hence25 head triples.
2. b != a+8 and c=a+49: the first card is untouched by the second swap.
   Bounds give a=34..40 and any b=0..40, hence287 head triples.

Thus the relation has312 triples. The first head cannot be25..33, and the third
cannot be7..15. This is exact for that local three-output equality pattern,
independent of the arbitrary entry deck. It is a necessary constraint within
the full cipher; satisfying multiple local relations is not a full physical key.

The full1036-cell corpus contains five ABA returns. In both raw-first-included
and raw-first-external frames they restrict ten head classes, removing exactly
90 candidate values. External-frame total domain mass falls37638->37548.
With the original three N673 trimmed-word hypotheses it falls33702->33612:
the hypotheses create no additional propagation through these relations.
All domains remain nonempty. Domain mass is not entropy or a count of keys;
this result provides no exclusion or demonstrated recovery benefit.

The equalities tested are explicitly hypotheses, in raw coordinates:
E2[40:71)=E2[75:106), E4[58:90)=E5[59:91),
E4[69:102)=W4[72:105). They are not an instruction to trust every isomorph.
All coordinates are zero-based/header-inclusive/half-open. External indices
are raw-1. No language, crib, input-symbol meaning or first-symbol role is found.

The exposed source673000 and fresh832000 share the external prefix/word input
topology. Their full1027-cell physical encryptions are replayed, and every true
input survives both policy closures. They contain three and one ABA occurrences
respectively; matching target ABA frequency is not claimed. Controls test
soundness, not significance or unknown-key recovery. All source/target structure
was exposed; no holdout prediction or model selection was performed.

Validation compares all68921 head triples at p83 against literal deck
transitions, plus tiny p5/p7 examples. A separate checker derives the closed-form
relation, uses inverse-position physical source replay, reconstructs the input
equality graph via connected components, and recomputes all eight closures
without importing the producer. All pass. Input/key/code hashes are recorded
in result.json and fresh.json; the sole actual corpus is data/corpus.json,
SHA2566daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.

The relation could become a redundant SAT propagator, but this small domain
reduction alone does not justify repeating another ten-minute full recovery run.
It does not resolve whether more global identifying constraints could help.

```text
uv.exe run --no-project python -B experiments/naugam_aba_support/run.py
uv.exe run --no-project python -B experiments/naugam_aba_support/check.py
```
