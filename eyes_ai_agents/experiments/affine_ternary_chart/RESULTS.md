# N681: smaller ternary encoding still fails blind chart recovery

The fresh known-affine source681000 returned UNKNOWN after600.488 total
seconds (600.432 native), with5,305,330 branches and147,874 conflicts.
Search began at0.63 seconds with16 workers, including a fixed-strategy
subsolver. This was actual search rather than a presolve timeout. No complete
source chart was returned. The prospective gate therefore kept the actual
Eyes fit unrun. This is not an affine-model exclusion or a plaintext result.

The conditional model remains the same as N676: one shared F9^2 grid with81
labels and two separate extras, three unknown invertible affine maps and a
line-fixing stutter, under four corrected trimmed read-head/input-word
hypotheses. Those hypotheses are not established equal plaintext. The new
encoding replaces9-value arithmetic tables with ternary integer products
and signed linear congruences, removes inverse-chart variables, and models
only active labels. Unmentioned labels can fill unused positions afterward.
An invariant extra-pair selector, structural three-point coordinate gauge,
Frobenius representatives and parameter-first partial fixed strategy remain
exact necessary chart choices, not source-truth hints.

The blind source model has2647 variables and2796 constraints before presolve;
the presolved model has7122 variables, including1229 integer products. The
previous N676 representation had53385 Boolean variables after presolve, but
on a different fixture: this is an observed size difference, not a controlled
speed benchmark. Neither run recovered a chart.

Fresh source generation uses seed681000 and the actual primary map domain
sizes26/29/27, without topology repair or resampling. Its active set has77
labels, largest component59 (actual68), seven invariant extra-pair candidates,
and1492 cached scalar products. Thus its graph is not an exact target match.
A separate supplied-chart diagnostic returned OPTIMAL in0.073 seconds. The
plan's full-chart-pinned diagnostic means all represented active chart
variables are pinned; unused labels have no native variables and are completed
canonically. Their final arbitrary positions may differ from the supplied
chart. This diagnostic checks encoding feasibility and is not blind recovery.
The fresh blind model received no chart, coefficient, extra-pair or other hint.

Independent standard-library audit: PASS. It regenerates the source and all
eight tiny full F3^2+2 fixtures, checks all5760 gauge charts across four
positive and four transposition-negative examples, independently replays
the pinned witness, and validates scalar formulas/carry bounds for81 products,
59049 affine sums and6561 determinants. It also checks parameter/log hashes,
worker count, presolved size, branches/conflicts, canonical unused-label
completion, and the failed gate/absence of an actual fit. This does not certify
native infeasibility or turn a pinned witness into recovery.

All1036 corpus symbols were loaded from data/corpus.json. The source and
actual maps use raw zero-based/header-inclusive/half-open coordinates and
explicit offsets1..L-1 in the four frozen windows. All actual data were
previously inspected; no untouched prediction, language or crib fit exists.
No recovered key exists. The source's known chart, model, code, corpus and
logs have exact hashes in result.json, source.json and source_fit.json.

This retry establishes that removing the large table/inverse expansion and
changing the branching strategy alone is insufficient at the frozen budget.
Do not repeat with another seed or more time as the only change. A useful
revisit needs a different inference principle or additional identifying
information. The actual affine hypothesis remains unresolved.

Commands:

```text
uv run --no-project --with ortools==9.15.6755 python -B experiments/affine_ternary_chart/run.py
uv run --no-project python -B experiments/affine_ternary_chart/audit.py
```

Result receipt SHA-256:
`86b2635f381c857b5605e8403026d88cf6670e5b7fa822475b902e4ed74db52d`.
Auditor SHA-256:
`d5c44fb4644dd9ee22e288c31eae18a35a6804b9ebcc50f9d0b6d66c1ac47613`.
