# H3/H5 alone require three post-output states and at least72 states overall

**Conditional deduction, not a key:** under N604's global reversible
perfect-isomorphism model, H3 and H5 alone require at least72 distinguishable
states, including at least3 different internal states compatible with output77.
One natural72-state candidate, AGL1(F9), is exactly excluded. Other groups of
order72 remain open.

No H1, H2/E4-E5 or stutter equality, input alphabet cap, language, fixed reset,
numeric chart or universal no-double premise is used. The two finite isomorphs
do not establish their equal-input/global-action interpretation.

## Memory bound from a three-point stabilizer orbit

Let A be the H3 map E4[68:102)->W4[71:105), and B the H5 map
W1[29:57)->E2[34:62). Set F=B composed_with A. Direct partial-map paths give:

```
77 ->A 79 ->B 77
22 ->A 43 ->B 26 ->A 21 ->B 40
```

Hence identity, F and F^2 all fix77 but send22 to22,26,40 respectively. They
are distinct point-stabilizer elements. This does not assert a closed cycle
22->26->40->22; only the three observed values are used for the general bound.

Under the global guarantee in N604, observable states form a regular action
of the transition group, and output relabelings are induced group actions.
A nonidentity symmetry cannot fix an observable state. Applying the three
stabilizer elements to a state immediately after output77 produces three
different post-output states still emitting77. Thus last-output-plus-one-bit
memory cannot cover this homogeneous model; at least three such states are needed.
This is conditional observable-state multiplicity, not a recovered memory layout.

The A/B raw-label graph component containing77 has23 vertices, so the output
orbit has size n>=23. Its stabilizer has size h>=3; orbit-stabilizer gives
|G|=n*h>=69. For group orders69..71:

-69 permits only n=23,h=3. Both Sylow subgroups are normal (their possible
 counts force1), so every order69 group is cyclic. Its output actions commute,
 contradicting the raw H3/H5 noncommutation already verified in N770/N772.
-70 and71 have no divisor n>=23 with quotient h>=3.

Therefore |G|>=72. N604/605 had larger bounds under more passage equalities;
this is a separate, smaller-premise certificate, not a revision of those runs.

One-cell trimming removes no H3 map edge and only H5 edge81->57, outside this
component. The stabilizer paths and noncommutation certificate remain intact.
The same72-state lower bound therefore holds for those trimmed interpretations.
The full and trimmed component tests are identical, not independent replications.

## Testing the affine group on the nine-element field

AGL1(F9) has72 elements x->a*x+b, a!=0. Represent F9 as F3[t]/(t^2+1).
Its element orders are1,2,3,4,8, with counts1,9,8,18,36. It is a concrete small
hidden-memory candidate at the lower bound, not a uniquely motivated mechanism.

If |G|=72, n>=23 and h>=3 force n=24,h=3. All order3 subgroups of this affine
group are translation lines and are conjugate. Thus the action on the component
must be its24-point coset action, up to chart equivalence. No83-output closure
or choice of other output orbits is needed for this necessary test.

The observed A-chain33->77->79->63->31->69->17 forces A order>=7, hence8 here.
The nonidentity product A B fixes79, so it has order3 in that point stabilizer.
The product is nonidentity because it takes13 to31. Thus B has inverse scalar
multiplier. Affine conjugacy normalizes:

```
A(x)=a*x
B(x)=a^-1*x+1
```

There are4 primitive multipliers a. With q(77) chosen among24 coset positions,
every other coordinate in the connected23-label component is forced. This
exhausts96 cases. All fail:48 edge contradictions and48 chart collisions.
Unknown entries, labels elsewhere or a larger output carrier cannot repair
this component while retaining this72-element group and the stated hypotheses.

The audit independently checks all288 eligible affine generator pairs are
conjugate to the normalized family. This is complete for AGL1(F9), not for all
groups of order72. No claim that the true state count must exceed72 follows.

## Validation

Two fresh hidden-chart23-of24 geometric controls802000/1 use conjugated
generators and omit positions0/23. Both recover12 chart representatives; these
are compatibility/gauge fits, not identification of the original key. They
are explicit geometric fixtures, not replacement ciphertext analysis corpora.

The independent auditor uses3x3 affine matrices over F3, group cosets as sets
of matrices, and independently rebuilt raw maps. It checks group closure,
element orders, all order3 subgroup conjugacy, normalization completeness,
both source fits and every one of96 rejection certificates. Assigned chart
coordinates in each certificate have verified constraint paths from the fixed
root; the collision or failed edge therefore forbids any extension. No unknown
solver or timeout is involved. Producer and auditor exit0, each under one second.

All1036 sole-corpus symbols loaded. Coordinates zero-based/header-inclusive,
half-open. No holdout, forecast, p-value, historical key, language or plaintext.
The regular state-action/global-isomorphism premise is a construction guarantee,
not a fact inferred from the sample. General state machines, nonuniform
isomorphism models, and other72-state groups are not excluded.

Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Exact input, source-key, program and result hashes are in result.json/audit.json.
Audit with `uv.exe run --no-project python -B experiments/strong_pair_memory72/check.py`.
No old-workspace executable dependency.
