# N685: sparse exact Gram cuts reject six exposed false readout graphs

All six saved invalid degree-consistent graphs from N614/N615 have exact
integer separating certificates. Each final vector has support five, so
its linear inequality uses five inclusion terms and ten shared-card terms,
with no products of unknown Boolean variables. All six inequalities hold
on all19 complete thirteen-card charts checked, including16 fresh labelings
and three exposed N614 generating charts. Independent audit: PASS.

This is a retrospective diagnostic on previously rejected graphs. No native
recovery fit, actual chart search, plaintext inference or model exclusion
was performed. It does not change any earlier failed gate. In particular,
the N614 actual-main and actual-full candidates retain their different
historical window-policy scopes; they are not a new corpus observation.

## Why every valid chart satisfies the cut

Let B have one row per eye and one column per card. A pair eye has two ones;
an auxiliary eye has a zero row. Its Gram matrix G=B B^T has diagonal2 for
included eyes and0 for auxiliaries. An off-diagonal entry is1 precisely
when two distinct pair eyes share a card. For ANY integer vector v,

```text
v^T G v = sum_card (sum_eye B[eye,card]*v[eye])^2 >= 0.
```

Writing unknown inclusion as a_i and shared-card adjacency as e_ij gives
the exact linear condition

```text
sum_i 2*v_i^2*a_i + sum_i<j 2*v_i*v_j*e_ij >= 0.
```

It holds regardless of which five eyes are auxiliaries. Eigenvectors are
used only to propose v; a negative floating-point eigenvalue alone is not
a rejection certificate. The saved certificate is checked entirely with
integer arithmetic.

For example, the old N614 actual-main fitted graph violates the condition
for weights v37=16,v56=9,v59=9,v65=-10,v68=-15, others zero: its exact
quadratic value is-214. This rejects THAT graph, not the pair mechanism or
any established shared-card relationship between those actual eye labels.

## Results and checks

| Historical false graph | Certificate support | Exact violating value |
|---|---:|---:|
| N614 source0 | 5 | -460 |
| N614 source1 | 5 | -270 |
| N614 source2 | 5 | -370 |
| N614 actual-main fit | 5 | -214 |
| N614 actual-full fit | 5 | -322 |
| N615 source candidate0 | 5 | -402 |

Values depend on vector normalization; they are not probabilities, ranking
confidence or evidence for a cipher family. All vectors were proposed at
the frozen scale16, then greedily made deletion-minimal while preserving
exact negativity. No coordinate can be removed from the final support
while retaining a negative value. Numerical proposal/processing took0.061
seconds; the independent standard-library audit took4.894 seconds.

The auditor rebuilds every historical membership/degree/partial-map
invariance condition, reconstructs actual maps from their saved raw corpus
coordinates, and checks every exact quadratic/deletion/normalization step,
coefficient list, final sparse inequality and cross-candidate value. It
regenerates all fresh charts independently, verifies the complete incidence
matrix identity B^T B=11I+J and G^2=11G+4aa^T, and checks each inequality
as a sum of13 squared integer card sums. The resulting rank13 and spectrum
(24 once,11 twelve times,0 seventy times including auxiliaries) are also
recorded as diagnostics; they are not needed to validate negative certificates.
Explicit tiny positive and negative matrix examples exercise both branches.

These checks establish sound linear separation, not practical full recovery
or a complete characterization of card graphs. A future fitted PSD graph
would still need direct star/pair reconstruction and compatible13-card
permutations for every partial map. PSD survival alone is not a readout
witness. No claim that the six exposed candidates are independent replications.

The next useful experiment is a prospective graph-recovery solver that adds
such global linear cuts to degree/map constraints, with a fresh source gate.
Unlike N615's common-neighbor cuts, these require no additional Boolean
product variables. Such a solver has not been run here. Local forbidden
induced card-graph patterns may supply additional small linear cuts, but
their completeness/soundness would need separate verification.

Sole corpus remains data/corpus.json, all1036 previously inspected symbols.
Raw coordinates remain zero-based/header-inclusive/half-open. There is no
recovered key; exact historical input/code, fresh chart and result hashes
are in result.json. No language, crib or untouched prediction is claimed.

Commands:

```text
uv run --no-project --with numpy==2.5.4 python -B experiments/pair_gram_certificates/run.py
uv run --no-project python -B experiments/pair_gram_certificates/audit.py
```

Result receipt SHA-256:
`99d1e674bad3f0c4a3b1e086ce7471747f6cd3502ee5663969699b66a6332316`.
Auditor SHA-256:
`895f91646ae9dc0950bfddef7c8f71ba1db4f1ea34b8f75b5ba2878a63fe64e2`.
