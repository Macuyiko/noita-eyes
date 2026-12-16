# Expose redundant integrality in the frozen29-card flow model

Same exact N848 rows, p29/D12/rightS2/K14, common reset, no PT ties or
language. Read its pre-generated848000/848001 source controls unchanged;
all keys/data and N848 outcomes exposed. The one substantive encoding
change: declare ALL occupancy and partner-flow variables binary, rather
than only841 root cells. These integrality requirements are already implied
by an integral root and physical transition uniqueness, so the set of full
keys is unchanged. Do not mistake322654 binary variables for that many
independent choices; later values are determined by the29! initial deck.

Purpose/falsifier: N848 spends most of120s in a large continuous root LP.
Test whether exposing integer structure improves presolve/propagation
enough to recover its known valid source. Success requires an unknown
physical training key frozen before exact source-key and87 reserve checks.
Both positives must recover before any83-card fit; stop after first failure.
Later pre-generated sources are UNRUN, not excluded/failed. No historical
prediction or new source independence claim.

Keep SciPy1.16.3/HiGHS1.8.0, zero objective, presolve enabled, threads16,
parallel=True,120s native /180s process guard, one call/source. No hints,
cuts imported, source-primal warm start, objectives, restarts or longer cap.
Only integrality mask and descriptive binary-count metadata change in the
worker. Retain logs to distinguish presolve/rootLP/branching; actual parallel
work is not inferred from option acceptance. Numerical INFEASIBLE or UNKNOWN
is not an exact cipher exclusion. Known truth is separately verified.

Independent audit: exact equality of training requests/model equations with
N848, immutable source controls, all-binary mask, source truth and every
returned primal by independent flow equations and integer-board replay,
native/external termination and predictions. This directly tests encoding
strength on exposed controls, not a general solver ranking or null p-value.
Full1036 actual corpus remains sole analysis corpus, loaded/hash checked,
never substituted with these benchmark fixtures and never fit in this plan.
