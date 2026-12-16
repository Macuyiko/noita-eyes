# Minimum experiment record

Keep this practical. A short record is enough; do not build another framework.

Before a substantial search, write:

1. **Model:** executable semantics, free parameters, input hashes, and which
   statements are hypotheses. State whether reversibility is required.
2. **Question/falsifier:** what observable would distinguish this from alternatives?
3. **Calibration:** recover planted synthetic examples; include negative controls
   that preserve the relevant repeats/counts/dependencies. Use the same fitting
   and selection budget, including hyperparameter searches, on real and controls.
4. **Evaluation:** freeze the key/model before predicting masked/held-out symbols.
   Specify what remains unseen and what was already inspected. If everything
   was previously seen, label the result retrospective, not blind discovery.
5. **Budget/stop:** limits and what a failure means. No post-hoc exceptions counted
   as success. Report solver UNKNOWN separately from proven INFEASIBLE.

Afterward record the result, limitations, command, hashes, and evidence location
in ledger.csv. Compare model/key cost in bits when comparing descriptions; include
cribs, lookup tables, exceptions, and selection costs. A shorter fit still needs
prediction and an independently implemented replay to support a solution claim.

Historical inventory entries are leads, not blanket exclusions. A repeated test
needs a stated reason (e.g. invalid old control, new data, or an untested scope).

Do not expand this baseline merely to collect more plausible mechanisms. Choose
the next experiment for its ability to distinguish explanations of observed data.

For large CP-SAT recovery searches on this24-logical-processor machine, use
`num_workers=16` by default (user preference,2026-11-11). Do not choose one
worker merely for reproducibility without assessing the performance cost.
Reserve single-worker mode for small encoding/oracle checks or explicit
benchmarks. Log worker count, seed, limits and machine resources; use the
same configuration for paired recovery controls and actual searches. Keep
historical frozen runs intact and store changed configurations separately.

Before requiring raw-key identity or complete key enumeration, identify
representation symmetries. Quotient proven equivalents or evaluate using
a justified global input-symbol renaming. Freeze any calibration label
alignment from training evaluation before checking reserve codes; never
use held-out truth to select keys. Do not retrofit a new metric to call
an earlier failed run successful.
