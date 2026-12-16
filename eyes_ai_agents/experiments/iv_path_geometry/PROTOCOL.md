# N200: exact positive-membership closure for partial reserve permutations

Frozen before fixtures/profile evaluation. N188 IV/common83reset/non-top
emit-swap-arbitrary82reserve/support<=30 model unchanged. For supplied u,
normalized prefix observations force M[t,x]=1, with M[t+1,x]=M[t,G(x)].
G unknown; assigned edges form a partial injection, hence disjoint paths and
cycles. No letters, language, uniform selectors or actual mechanism established.

NEW deduction: for an open directed path v0->...->v_(L-1), define
D=union_i {t+i : observed(t,v_i)}. All forced membership cells on this path
are exactly those (t,v_i) with t+i in D. For a closed cycle, reduce these
indices modulo L. This is the least positive closure under assigned-edge
equivalences, without arbitrary unassigned-edge completion. Each cycle's
forced count per row is constant popcount(D mod L); a path's row count is
popcount(D intersect [t,t+L)). Components add. Any row>30 soundly rejects
ALL completions of this partial injection. Passing is necessary only.

Question before implementing another large search: how early does this hard
cap actually prune edge choices on fresh source-sized examples? Do not mistake
correct closure for an effective full-key solver. No full unknown-key fit or
actual Eyes partial permutation scoring in this experiment.

Tiny exhaustive closure oracle: m1..4,T2, ALL partial injections and ALL2^(m*T)
positive masks, compare path formula against independently built finite
membership-cell equality graph connected components. Every computed closure
bit must agree, not just the maximum count. For every tiny partial injection,
every completing full permutation and every positive mask, verify partial
closure is a subset of full closure. Bound-rejection soundness follows for
every cap. Count checks and exact digest. No unknown recovery claim.

Fresh sources200001..200004: random83deck/arbitrary82reserve/30selectors,
randomIV/IIDuniform selectors at the nine original lengths, no rejection.
Related global relabelings200101..200104 and true-head token split-shuffle
controls200201..200204; controls preserve IV/per-panel split counts, not motifs
or all-head counts. They are calibration diagnostics, not Noita p-value nulls.
Generate using hash-bound N198 small mechanics helpers. All sources receive
their true u and their true normalized G, solely to reveal partial edges.
Controls receive the SAME supplied source G edge order, not a fitted key.

Reveal each source's true82 edges in a random order (seed200301..200304).
At depths0,8,16,24,32,40,48,56,64,72,80,82, compute exact forced rows and
evaluate EVERY possible remaining tail->head edge (includes closing a path).
Record all candidate endpoints/forced-row maxima, rejection counts and how
many supplied-true remaining edges survive. Both globals and controls use
the transported/same reveal order. Same full candidate evaluation budget;
no ranking, refit, retries or hidden alternate edge orders.120s safety per
dataset checked between depths; interruption UNKNOWN, no exclusion.

Recovery check: every original/global supplied-key partial scope must remain
cap-feasible and retain ALL true remaining edges; all82 edges yield exact
required A support. Arbitrary shuffle scope may be infeasible. This validates
pruning with supplied information, NOT blind key recovery. Profiles are
dependent nested partial states, not replications. Original/global views related.

Independent checker reconstructs tiny graph closures, RNG/physical source
outputs/normalization/control shuffles, all component closures/candidate row
counts/depths/edge orders/invariance and exact hashes. Supplied key hashes bound.
No actual inference admitted whatever outcome; future search needs own frozen
budget/gates. No SAT/native solver/game execution/network or language fits.

Sole actual corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
full1036cells loaded for original lengths, otherwise untouched/unfitted. Prefix
full[0:floor(2*n/3)) gives9IV+679body;348suffix excluded from profiles. Actual
already exposed. Coordinates zero-based/header-inclusive/half-open, t=fullpos-1.
