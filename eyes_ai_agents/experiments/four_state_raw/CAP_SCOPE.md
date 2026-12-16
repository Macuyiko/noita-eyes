# Separate capacity-scope check

The four-state/full37-code and availability-domain<=37 native tests were
INFEASIBLE; the actual domain-CNF proof emitter timed out at120s. Preserve them.
Check whether the domain obstruction needs the input-alphabet cap at all.
Use14nonempty proper state subsets, one per observed symbol, and forbid
D_y subseteq D_x on every directed bigram x->y. No count/flow/chronology/reset
constraint. Known source domains validate necessity; target/control bigram sets
are identical and are not independently replicated by re-solving them.

Budget one CP-SAT16worker30s run,seed785, log diagnostics. No objective/fit or
word policy. SAT is only a necessary-domain witness; UNKNOWN excludes nothing.
If UNSAT remains native until a separately recorded proof validates it. Do
not change original37-code results, budgets, or proof receipts. All target data
exposed/full1036/zero-based/header-inclusive/half-open. No language claim.
