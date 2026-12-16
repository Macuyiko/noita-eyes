# Relative-code orbits and physical rank lifting

All 16 fixed source assignments from N1142 admit one shared
homophonic table in the finite orbit model. **None of the returned
complete code assignments comes from a single rank chart.** The
generating code assignments recover both planted charts. The
difference gives a concrete way to test and reject fitted orbit
witnesses before treating them as possible decryptions.

## Finite orbit model

For four distinct points, changing their order acts on the
cross-ratio by one of six fractional-linear transformations.
Over GF(83), the 81 non-special values split into thirteen
six-element orbits and one three-element orbit. In the step-ratio
rule, take infinity as a fixed fourth point. Negating the ratio
gives the same cross-ratio convention as the projective rule.
Returns to a frame point supply fixed special codes separately.

Give each observed unordered set of four points one canonical
relative code. Its oriented values must agree with the source
letters through one shared meaning table. In each unordered
previous-eye frame, distinct current eyes must have distinct
normalized codes. Any physical rank chart would satisfy both
requirements. A single-orientation group with no shared-frame
constraints only needs the requested letter available in a
non-special slot, and is expanded to an explicit code after
solving.

Test both retained source assignments for each combination of
decoder and normalized book profile, using all 1,000 decoded
positions across nine panels. The first-symbol treatments have
the same frames in this scope. The two physical N1142 controls
pass with their generating charts pinned and in a blind SAT
solve. Every fixed Eyes source assignment is also SAT under
this relaxation. This adds orientation and distinct-code
constraints beyond N1142's pair equalities.

## Reconstructing ranks from fixed codes

Choose an anchor triple based on the largest symbolic closure,
before considering code values. Normalize it to 0, 1, infinity.
For the step-ratio rule the infinity point itself is an anchor.
For the projective rule the normalization may put one raw eye
at infinity. A later projective transformation can move the
omitted point to infinity to recover finite rank coordinates.

Given three ranks and a specified cross ratio, solve for the
fourth, then check distinct ranks and every closed equation.

| Frozen assignments | Constrained groups only | After completing singleton groups |
|---|---|---|
| Eight Eyes step-ratio fits | Eight contradictions | Eight contradictions |
| Eight Eyes projective fits | All stall at six known ranks | Eight contradictions |
| Blind step-ratio control fit | Contradiction | Contradiction |
| Blind projective control fit | Stalls at five known ranks | Contradiction |
| Two generating control assignments | — | Both charts recovered up to the chosen gauge |

The singleton completions are arbitrary. Rejecting a complete
assignment does not reject the source offsets or a different
assignment of relative codes. In the step-ratio cases the
contradictions already occur before those completions are added.

## Learning from physical contradictions

For the step-ratio plant, trace each contradiction back to the
few canonical code assignments it uses and block that combination
in the persistent SAT instance. The blind control reaches the
limit of 128 learned clauses without a recovered chart. Each
clause uses three to seven canonical-code choices. The best
attempt derives nine ranks beyond the three anchors before a
contradiction. The target refinement remains unrun under the
planted-key gate.

The independent audit verifies all 18 orbit witnesses, 38 lift
traces and 128 learned clauses. It reconstructs each clause's
contradiction using only the listed equations and confirms that
the generating chart survives every cut. Coordinates are
zero-based, header-inclusive and half-open. Corpus, source,
solver input and result hashes are archived. All evaluated
source offsets and Eyes data had prior exposure.

The remaining question is whether any of the fixed source
assignments has a different orbit witness that lifts to a
physical rank chart. The current finite-model fits do not
establish that, and no plaintext is recovered.
