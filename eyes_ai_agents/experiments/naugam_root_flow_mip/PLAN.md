# Root-integral swap-flow MIP on the two exposed thirteen-card controls

New formulation, not an extended N846 LP run. Use its exact coupled head /
passive-partner equations, but mark only the p*p INITIAL occupancy cells
binary. All later state and partner-flow variables remain continuous.
Integral root => unique emitted head and unique partner card => exact
integer next state, inductively. A returned root is accepted only after
exact physical replay, so numerical MIP tolerance is not a cipher claim.

Scope: p13/D5/rightS1/K6, common arbitrary starting deck, source846200/1
from N846, all their117 training cells/39 reserved each. Both source keys,
all data and the failed LP solutions have been exposed. No truth hints,
warm start, imported clauses, language, or PT-word equalities enter fitting.
The initial key remains an unknown13! choice; binary root cells encode it
redundantly. Do not claim polynomial key recovery from169 binaries.

Falsifier/gate: unknown fitting fails if it returns no physical integral root
within60 native seconds per source. Any first root is frozen before exact
source-key comparison and39-cell reserve prediction under original source
heads. A different valid training key is compatibility, not source recovery.
Both controls must recover/predict before a larger dimension is justified.
No actual/83-card fitting under this plan.

SciPy1.16.3 MILP / bundled HiGHS, zero objective, presolve enabled,60s native,
90s external process guard. Explicit threads16 and parallel='on' forwarded
to HiGHS (SciPy emits a known option-forwarding warning). Do not infer actual
16-core use from this request: retain native log/phase/iteration/node counts.
One call per source, no restart/seed/solver/options sweep. Parent persists
each terminal outcome, does not restart after an observation timeout.

Controls: same settings/budget on both positive sources. Source0 is the
LP-integral easy control; source1 is the LP-fractional recovery question.
Known source vectors are validated in N846 independently and are not hints.
Reuse its exhaustive7-card corrupted negatives as encoding controls; no
unprovable13-card negative selection. All fitting budget choices identical
for both positives, first feasible physical key stops selection.

Independent audit: all returned primal occupancy/flow equations, root
integrality, literal array vs stationary-frame physical replay, no truth
pins in model, native/external statuses, source/key/code/input hashes.
Numerical solver infeasibility is not an exact exclusion. UNKNOWN or an
external stop is not an exclusion. Register the actual outcome and baseline
verification; do not change this model after evaluation to call it success.
