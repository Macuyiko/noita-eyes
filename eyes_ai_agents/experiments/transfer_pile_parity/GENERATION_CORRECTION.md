# Prospective source-validity correction, before any target evaluation

The original generator aborted at seed656006, start0, panel E2, raw83:
the selected rank did not exist. No target equations were evaluated. Preserve
original_run.py, original PLAN.md and abort.json; this is an aborted control
batch, not a successful original experiment.

Keep the cipher model, necessary equations, target cases, seeds, rank palette,
source deck generation and controls unchanged. Replace unconstrained random
bank selection by explicit source-validity constraints. A Boolean per input
equivalence class selects the bank. Every panel prefix has cumulative balance
sum(2*b-1) in[-24,24], guaranteeing initial41/42-card piles never shrink below
17 cards. Ranks1..8 therefore exist. Draw the original random bank/rank choices
once; preserve ranks and use the bank draws as generation hints. Solve the
validity constraints with16 workers,10 seconds and the source seed, stopping
at the first feasible assignment. No target information, key-recovery result,
parity-test outcome or fitted chart is used for this source construction.

If any generation solve fails, stop before target evaluation again. Do not
retry seeds or extend budgets. Audit frozen inputs against the explicit balance
constraints and literal physical piles; native assignments are not claimed
bitwise reproducible across parallel solver versions. This prospective change
repairs an invalid control generator; it does not reinterpret any target result.
