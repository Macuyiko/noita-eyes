# N199: conditional true-head multi-lag permutation coordination

Frozen before source generation/fitting. N188 model unchanged: IV swaps without
reserve update, common83reset, non-top body emit/swap then arbitrary82reserve
permutation, support<=30, no language/crib/cycle restriction. NEW estimator
coordinates powers G^1..G^8, rather than separately estimating each transition.
First test SUPPLIED TRUE u, unknown G/A. This is an oracle diagnostic, not joint
unknown-head recovery; no actual Eyes fit is authorized by a conditional pass.
Failure here leaves the all-head stage UNRUN. Earlier failed gates unchanged.

Sole actual analysis corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036cells already exposed, lengths99,103,118,102,137,124,119,120,114.
Fit prefixes full[0:floor(2*n/3)),9IV+679body.348suffix cells excluded from
fitting. Coordinates zero-based/header-inclusive/half-open, t=fullpos-1.

For each lag l=1..8, integer C_l[x,y] sums normalized empirical token frequency
products f_(t+l)(x) f_t(y). Use common LCM of all contributing n_t*n_(t+l),
equal weight per eligible time/lag, no fitted lag weights. Objective
J(G)=sum_l sum_x C_l[x,G^l(x)]. At ideal full membership frequencies the true
G maximizes EVERY lag term by N198's temporal-column squared-distance argument.
Finite-sample identification and Noita uniform independent selectors remain
unproved. Overlapping lag/time samples are dependent, not replications.

Initialize G with N198 exact lag1 Hungarian assignment, deterministic row/column
order. Evaluate all3321 image-transposition neighbors for each pass with pinned
NumPy2.5.4 int64; choose maximum J, lexicographically first pair for ties. Only
strict increases accepted. At most64 accepted passes, stop at first local
maximum. Every visited G gets its exact prefix-required support union. Select
minimum support, then maximum J, then earliest step. No random restarts,
alternate weights, suffix-guided selection or post-evaluation rescue.
Safety120s per dataset, checked before each neighbor batch; UNKNOWN if exceeded,
retain completed history, no retry. This is a Python safety check, not hard wall
termination. Audit time separate. Record batch score hashes and all moves.

Fresh sources199001/199002: same random83deck/arbitrary82reserve/30selectors/
randomIV/IIDuniform selector generation order as N198, original nine lengths,
no rejection. Related global views199101/199102, not independent sources.
Controls199201/199202 independently shuffle each true-head token prefix/suffix
then invert ownership, preserving IV/per-panel split counts, not motif/all-head
structure. Source diagnostic controls only, no statistical Noita conclusion.
All6receive identical budget and method, supplied corresponding true u.

Gate: ALL4original/global cases must finish and yield verified prefix support
<=30. Freeze selected G/A before348suffix membership diagnostic. A pass only
qualifies this conditional diagnostic, not literal-key/letter recovery or target
fit. Failure falsifies this finite estimator capability, not arbitrary reserve.

Recovery checks before fresh fitting: same72 tiny exact assignment cases as
N198 with fresh199800 seed; compare batched powers/objectives/allneighbors on
64tiny random matrices/permutations (199900) against independent scalar loops.
Tiny ideal membership checks cover all442 reserve<=4 G/A pairs, trueG optimal
at every lag and all candidate G joint scores bounded by truth.
Independent checker reconstructs all source RNG/physical outputs and controls,
separate ownership, C_l, initial Hungarian dual certificates, EVERYneighbor
batch objective/move/tie/stop, exact support union/selection/suffix and hashes.
No fitter imports. No native SAT, game execution or external sources needed.
