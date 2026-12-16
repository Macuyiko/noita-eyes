# Whole-prefix SAT tracks for the remaining R3 triggers

Read the full 1,036-symbol corpus with raw 0 external. The model is common reset, arbitrary initial order, read positions [0,K), one fixed rotation for a nonzero head and a fixed alternative permutation for head zero. The exact solver uses either all 1,027 body symbols or the first 28 per panel as stated. Previously exposed data, no language model and no aligned-plaintext assumptions.

The tree of literal prefixes shares update variables and slot states where the bodies agree. For each tracked label choose exactly one initial slot and require distinct slots between tracked labels. Given that choice and each successive binary update, impose the literal trajectory by implication. A read of a tracked card enforces head zero in the trigger branch and a feasible nonzero input in the other branch. A trigger also forbids a tracked nonemitting card from occupying slot zero. Backward then forward per-card domain pruning preserves every physical trajectory. Clauses track up to 83 labels, increasing in batches. With fewer than 83, unsatisfiability suffices for exclusion because every full key would satisfy the relaxation. Satisfiability of the subset proves only relaxed compatibility. With all 83 tracked, assign the root from the model and replay it physically.

## Proof-checked width exclusions

Only eight tracks over the first 28 body symbols of all nine panels suffice for each contradiction.

| Trigger | Stride | All widths through |
|---|---:|---:|
| Tail reversal | 23 | 18 |
| Faro | 42 | 8 |
| Mongean | 13 | 11 |
| Inversion | 22 | 8 |

For the parameter settings in this table, these are stronger bounds than the necessary filters. They are proved lower-width exclusions and not claimed sharp optima. Initial proofs use widths 15,5,7,6. A bounded widening pass raises them to the displayed values. CaDiCaL emits text DRAT on all eight frozen CNFs; drat-trim reports VERIFIED for each. The audit regenerates the exact clause files. Four synthetic controls at the initial widths pass a literal-trajectory clause check under the true key and schedule, with Python physical replay. None of the tested settings is retired at its maximum width by this result.

## Wider searches

At width 37 and stride 37, four all-label 28-cell models each return a physical prefix key for the Eyes. Frozen prefix keys reach 28-32 body symbols per panel. The full-body tail-reversal run under caps of 1,500 / 4,000 / 8,000 / 12,000 additional conflicts for 8 / 16 / 32 / 83 tracked labels hits every cap. The final formulation has 6,053,705 variables and approximately 12.6 million clauses. The width-37 synthetic tail-reversal 28-cell run finds satisfiable relaxed 8- and 16-track models, then caps with all 83 despite the planted schedule and chart satisfying the clauses. No cap implies incompatibility. No recovered full key or plaintext.

Paths and hashes tie each proof and all sampled keys to the sole corpus and the inherited parameter grid. Raw coordinates zero-based header-inclusive and intervals half-open.
