# Complete order72 catalogue exclusion under H3/H5 global symmetry

**All50 catalogue groups of order72 fail.** Under the N604/N802 global
perfect-isomorphism model and H3/H5 equal-input interpretation, the observable
state count is therefore at least75: N802 excludes smaller orders, this test
excludes72, and orbit divisibility excludes73/74. No75-state construction,
historical state count, key, plaintext or language is recovered.

The group-classification coverage is trusted to GAP's Small Groups library.
Every exported table and action certificate is independently checked, but this
experiment does not re-prove the library's classification completeness.

## Exact model

Assume a finite reversible transducer on one reachable state orbit, quotient
observationally equivalent states, and require the global all-word/all-start-state
perfect-isomorphism guarantee in N604. The resulting observable state action is
regular. Interpret only H3 and H5 as equal input words inducing global relative
output actions. These are model hypotheses, not consequences of two finite CT
isomorphs. No H1/H2/stutter, language, input alphabet cap, common reset or
universal no-double requirement is used.

N802's raw A/B paths force an output orbit with at least23 labels and a point
stabilizer of size at least3. At group order72, the orbit must therefore have
24 positions with stabilizer order3. The actual23-label component can have an
arbitrary chart into those24 positions, with one unused position; no numeric
output chart or complete83-output carrier is imposed. Labels outside the
component are not fitted: failing this necessary component already refutes
the72-state group under the hypotheses.

## Trusted catalogue and reproducible runtime

The [SmallGrp package](https://gap-packages.github.io/smallgrp/) describes its
library as a complete irredundant list for each included order. The pinned
installed runtime reports GAP4.10.2/SmallGrp1.3 and NumberSmallGroups(72)=50.
It is not claimed to be the latest release.

We export the full72x72 multiplication table and identity for SmallGroup(72,i),
i=1..50. The official core-container image is pinned by immutable digest:

```
gapsystem/gap-container@sha256:b93bd242335adf5d0fc575e8e9d1bda840e711ff133b528722deb8b43f9fc66a
```

The GAP export runs locally with network disabled. Exact raw tables, export
script, versions, source links and image digest are retained. The kernel emits
two syntax warnings about globals captured by the export lambda and completes
with exit0; independent group-axiom checks validate every resulting table.
No corpus data are sent to an external computation service.

## Complete action enumeration

For each group table:

1. Enumerate all order3 subgroups and their conjugacy classes. A normal
   stabilizer would make the observed A B product trivial on the whole orbit,
   contrary to its fixing79 while moving13->31. Thus normal classes are excluded.
2. Construct every remaining24-point coset action. Enumerate A conjugacy
   representatives of order>=7, as required by the observed seven-vertex chain.
   Conjugating A is a point-coordinate gauge, not a parameter restriction.
3. Enumerate F=A B of order3 with a fixed point, and B=A^-1F of order>=4.
   Require A/B to generate all72 elements: their generated subgroup already
   needs at least23*3=69 elements, and no proper subgroup can be that large.
4. For every candidate pair, exhaust all24 possible coordinates of label77.
   Propagate all component edges and injectivity; save every forced-coordinate
   collision or edge contradiction.

After structural filters, only5 groups have eligible generator pairs. The
remaining candidates are:

| SmallGroup ID | Eligible subgroup actions | Generator pairs |
|---|---:|---:|
|[72,12]|1|48|
|[72,19]|2|32|
|[72,25]|3|24|
|[72,39]|1|32|
|[72,42]|2|40|
|Total|9|176|

All176*24=4224 chart-root choices reject:1272 edge contradictions and2952
collisions. All34 nonnormal subgroup classes are accounted for, including those
with no eligible generator pair. Nothing is UNKNOWN or budget-limited.
Producer enumeration, including source fits, takes about0.05seconds after export.

This covers every order72 group in the trusted catalogue and every relevant
output action/initial chart for the component. Other output orbits or additional
possible symbols cannot repair the necessary component. It is broader than the
two specific72-state checks in N802/N803.

## Calibration and independent audit

Two fresh hidden-chart full24-point geometric fixtures804000/1 use the first
and last eligible catalogue cases, seeded conjugacies and charts. The fitter
searches every subgroup/candidate/root case for each source's group, without
the chart or generating pair. Both fit, with192/24 compatibility representatives.
These are not unique generating-key recoveries, whole-corpus ciphertext
benchmarks or original plaintext predictions. No geometric fixture replaces
data/corpus.json.

The independent auditor checks:

- all50 table identities, inverses/regular permutations and18,662,400
  associativity triples;
- element orders via permutation cycle orders, conjugacy classes via generator
  orbit walks, every subgroup/candidate filter and every coset action;
- every assigned coordinate in every rejection has a valid constraint path from
  the fixed root, and its final contradiction forbids all extensions;
- both source charts/generators and all found source component witnesses;
- an explicit72-element multiplication-preserving isomorphism from the earlier
  independently constructed S4 x C3 group to catalogue group[72,42];
- raw corpus maps, stabilizer paths, long chains and equality of the full/trimmed
  core problems.

The complete audit takes about0.52seconds and exits0. An initial auditor-only
parenthesis typo was corrected before validation; no table, search result or
producer clause was changed. The producer and GAP export also exit0.
The audit proves the table/action calculations, not catalogue completeness.

## Lower-bound consequence and limits

N802 gives at least72 observable states under these global symmetry premises.
All50 order72 groups now fail. For group order m=73 or74, there is no divisor
n>=23 with m/n>=3, so the required output orbit/stabilizer cannot exist.
Thus the conditional bound is **at least75**, not an identified state count.
Order75 is not classified or tested in this experiment.

This is not an exclusion of arbitrary/nonuniform state machines, multiple
unrelated reachable orbits, alternative plaintext interpretations, GAK/XGAK
generally, or simple rules with large state spaces. It supplies no historical
recipe, key or text. Do not retry this same catalogue/chart space with another
solver or reinterpret failure as statistical evidence for a larger model.

All1036 sole-corpus symbols loaded and previously exposed. The test uses the
H3 E4[68:102)~W4[71:105) and H5 W1[29:57)~E2[34:62) raw maps. One-cell-trimmed
variants give the identical tested component, not independent replications.
Coordinates zero-based/header-inclusive/half-open; no cross-panel concatenation,
holdout, forecast or null probability. N770-type controls preserving these exact
maps would preserve the same algebraic certificate, not create independent tests.

Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Catalogue SHA256:
`18fa6e17ca248f5100fbf29e9c420d5794bdfe791785195a3bb837b2aeafcd20`.
Exact source-key, program, table, input and result hashes are in result.json/audit.json.
Audit retained artifacts without Docker:
`uv.exe run --no-project python -B experiments/catalogue72/check.py`.
SOURCES.md and export.g document the optional pinned re-export; no old-workspace
executable dependency is used.
