# Thirteen-card gate after successful seven-card recovery

The two seven-card cases each have exactly one physical training key, both
recovered by the zero-objective LP, and18/18 reserve predictions each. Both
corrupted negatives are exhaustively impossible and return numerical LP
infeasible. All four feasible primal vectors independently checked.

Freeze two fresh p13/D5/rightS1/K6 controls, seeds846200/846201. For each,
generate one uniform initial deck and three independent random input panels
of length52. Fit their39-cell prefixes (117 total), reserve the last13 each
(39 total). No resampling, target fitting, or parameter selection. Keep the
same coupled-flow equations and first-integral-key selection.

Zero objective then up to16 root-only random linear objectives using NumPy
seed846300+case. Per-call10s native limit,120s per case including construction,
300s external guard. Stop this case on nonoptimal native status; remaining
objectives are UNRUN, not failures. On fractional feasible results continue
within that fixed budget. Stop the ramp if either case fails to recover an
integral physically valid root; no83-card attempt. Numerical integrality
tolerance1e-6 is followed by exact integer-deck replay, which is decisive.

Known truth assignments are checked only in separate encoding validation,
never supplied to the unknown fitter. At the first returned physical key,
freeze it before comparing reserve ciphertext under the source input heads.
Record exact key equality and predictions. Unlike the seven-card controls,
13! initial keys are not exhaustively enumerated; alternate valid keys are
not called false merely because they differ from source truth.

No new corrupted negatives are selected at13 cards, because exhaustive
ground-truth infeasibility is unavailable at this size. Previous exact
seven-card negative controls validate rejection semantics. These two are
recovery controls, not null-distribution or timing-ranking experiments.
Record full native statuses, iterations, primal vectors and residuals;
independently check all saved flow vectors and physical predictions.
All actual data and benchmark rule are exposed; no historical blind claim.
