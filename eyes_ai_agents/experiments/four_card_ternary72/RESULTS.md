# Four-card permutations plus an independent ternary dial fail H3/H5

**Exact conditional exclusion of S4 x C3 as the72-state group.** All480 root
embeddings in its two relevant output actions fail. This is a different
candidate from the affine72-state group excluded in N802. It does not exclude
all groups of order72 or every possible coupled four-card/dial device.
No actual key or plaintext was recovered.

## Model and scope

Assume N604's finite minimal reversible/global-perfect-isomorphism model, so
observable states carry a regular group action. Interpret only H3 and H5 as
equal input words inducing global relative output maps A and B. There is no
H1, H2/E4-E5 or stutter equality, language, input alphabet cap, common reset or
universal no-double premise. The finite isomorphs do not establish these hypotheses.

The concrete state group is the direct product of four-card permutations and
an independent ternary dial, S4 x C3. Fixed per-input card permutations and
fixed dial increments act in this group. A device with state-dependent coupling
between them may have a different group and is outside this exclusion.
The test permits arbitrary equivariant output representations and unknown label
charts, not merely the familiar12-output top-card-plus-dial readout. N345's public
interface inspection did not test this arbitrary83-label action problem.

## Why only two24-position actions matter

N802 independently establishes, from H3/H5 alone, an output orbit of size>=23
and a point stabilizer of size>=3. At group size72, divisibility forces exactly
24 positions and stabilizer order3. The observed partial-map component contains
23 labels. Both full and one-cell-trimmed window conventions give the same
component and constraints, so one exhaustive component test covers both.

S4 x C3 has13 order3 subgroups, in conjugacy classes of sizes1,4,8:

- The central dial subgroup. A stabilizer of this type is normal and acts
  trivially on the whole orbit. It cannot host A B, which fixes79 but moves13
  to31 inside the same component.
- A pure three-card cycle in S4.
- A diagonal subgroup combining a three-card cycle with a dial increment.

The latter two give the two remaining24-point coset actions. All output charts
on this component are allowed; other labels/orbits do not enter the test.

## Complete finite normalization and enumeration

The group element orders are1,2,3,4,6,12. The observed seven-vertex A-chain
33->77->79->63->31->69->17 forces A order12. All12 order12 elements can be
normalized to A=(1,(0123)) by a card conjugacy and possible dial inversion.
These automorphisms preserve the two noncentral subgroup conjugacy types.

For each type, enumerate every B among the72 group elements, retaining only
necessary conditions:

- B order>=4, from20->19->49->31.
- A B is nonidentity order3 and has a fixed coset position, since it fixes79
  but moves13->31.
- A and B generate all72 elements. A smaller generated subgroup cannot support
  a>=23-position orbit and a nontrivial order3 point stabilizer: it would need
  at least69 elements, while a proper subgroup has at most36.

This leaves8 B choices for the pure subgroup and12 for the diagonal subgroup.
For each, try every24-point coordinate q(77); connectivity forces every other
coordinate of the23-label component.

| Stabilizer type | B choices | Root embeddings | Actual compatible |
|---|---:|---:|---:|
|Pure card cycle|8|192|0|
|Diagonal card/dial cycle|12|288|0|

Every failed root has a saved forced-coordinate collision or edge contradiction.
No unknown map entry or choice elsewhere in the output carrier can repair it.
This is complete for this specific state group and the stated global actions,
not an enumeration or classification of all72-state groups.

## Calibration and independent audit

Two fresh23-of24 hidden-chart geometric sources803000/1 use the pure/diagonal
actions, seeded generator conjugacies, and omit points0/23. Both recover valid
component embeddings (24 and12 respectively). These are gauge/compatibility
witnesses, not unique source-key recovery or a full-cipher recovery claim.
They are explicit geometric fixtures, never substituted for the analysis corpus.

The independent auditor represents the group as permutations of12 card/dial
points rather than producer pairs. It constructs cosets as sets of permutations,
checks group closure and element orders, enumerates all13 order3 subgroups and
their three conjugacy classes, and validates all12 A normalizations. It checks
every B filter, all480 forced-coordinate rejection certificates and both source
fits. Every assigned coordinate has a verified raw-map path from the fixed
root; each contradiction therefore blocks any extension of that root.

Producer and auditor both exit0 in under one second. No solver timeout,
statistical comparison, forecast, language or plaintext recovery is claimed.
There is no reason to retry this same group/chart space with a different solver.
Other groups of order72 remain open; the general lower bound remains72.

All1036 sole-corpus symbols loaded and previously exposed. Coordinates are
zero-based/header-inclusive/half-open. H3 E4[68:102)~W4[71:105),
H5 W1[29:57)~E2[34:62); one-cell-trimmed versions independently agree on the
tested component. Their equality is not a second independent replication.
Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Exact source-key, input, program and result hashes are in result.json/audit.json.

Audit retained artifacts:
`uv.exe run --no-project python -B experiments/four_card_ternary72/check.py`.
No old-workspace executable dependency.
