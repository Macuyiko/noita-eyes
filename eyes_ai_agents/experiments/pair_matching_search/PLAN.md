# N682: eliminate relative card permutations by exact matching

Frozen before fitting, 2026-11-12. The Eyes are unsolved. Same unestablished
78 unordered pairs of13 cards plus five separate auxiliary symbols model as
N612--N615/N639. One arbitrary shared pair chart, four arbitrary13-card
permutations, arbitrary permutations on the auxiliary class. Invertibility
required. Four corrected trimmed input/read-head equalities are hypotheses:
(E2,39,E2,74,32),(E4,57,E5,58,33),(E4,68,W4,71,34),
(E1,33,W1,33,17), offsets1..L-1. All1036 symbols loaded from the sole corpus
data/corpus.json; positions zero-based/header-inclusive/half-open. Everything
in this corpus was previously inspected. No held-out prediction, language,
crib, cipher history, or historical construction is assumed.

New inference principle: optimize only the bijective chart. Eliminate every
relative card permutation EXACTLY at each chart proposal. If B[a,u] says eye
a's pair contains card u (zero for auxiliaries), form for each partial map m
W[u,v]=sum_(a->b) B[a,u] B[b,v]. A maximum-weight bipartite matching gives
max_P sum_(a->b) |P(pair[a]) intersect pair[b]|. The error is
sum_(a->b)(included[a]+included[b]) minus that optimum, summed over maps.
This is half the squared incidence mismatch. It is nonnegative; zero iff
all supplied edges have the correct shared pair images and class membership.
Thus zero gives a directly replayable readout witness. A nonzero minimum
found heuristically gives no exclusion or meaningful probability.

Auxiliary sets are exhaustively all unions of observed graph components
totaling five labels. Every chart assigns all78 pair slots bijectively to
the remaining labels, so pair uniqueness and class invariance hold throughout.
Each random restart selects an auxiliary set uniformly. Native simulated-
annealing heuristic uses exact inner Hungarian assignments, random chart
transpositions and matching-guided swaps, not endpoint/degree/common-count
SAT retries. It does not sample a claimed equilibrium distribution.

Frozen search:16 native nogil worker threads, independent explicit uint64
LCG states, base seed682, 25000 proposals per batch, temperatures cycling
0.5/1/2/4 down to0.05 geometrically. Proposal70% matching-guided (forward
mapped source pair to swap into destination),30% uniform distinct pair-label
swap, with invalid/unchanged guides falling back to uniform. Metropolis-style
accept exp(-delta/T). Every fourth batch starts a fresh chart/aux set; other
batches restart from that worker's best chart. Record actual completed
proposals/batches/restarts and best witness/score. No tuning after target.
600 wall seconds per source/target phase, checked between batches; bounded
cleanup may exceed the nominal cap by at most one finite batch per worker.
Stop workers after the first verified zero or the budget. JIT excluded.
No CP-SAT or presolve applies. No competing heavy jobs.

Calibration:8 fresh four-card/six-pair fixtures, four positive partial-map
examples and four full single-transposition negatives. Compare native scores
for all720 charts each against independently enumerated24-card-permutation
optima; global optimum decisions are exact only for these tiny fixtures.
Check incremental updates/rollback against complete W reconstruction on
256 fresh swaps. Known source chart must score zero before blind recovery.
Fresh source682000: arbitrary83-label chart, three random13-card and5-aux
permutations sampled on actual26/29/27 domain sizes; stutter is a3-cycle on
cards and identity on auxiliaries, with eight sampled fixed pairs, two fixed
aux labels, a moved two-edge chain and one other moving edge. No graph repair
or resampling. This stutter is a calibration recipe, not an actual constraint.
Source is a relative-map fixture, not full encrypted messages. Record topology.

Require any zero-error complete source chart, without source truth supplied
to workers, before actual admission under identical600-second settings.
Known chart score/replay is an encoding diagnostic, not recovery. If no zero
appears, actual stays unrun; source failure is UNKNOWN, never infeasible.
Even a target zero is compatibility only: the auxiliary encoder, input
alphabet, update recipe, plaintext and key history remain unresolved.

Independent audit: polynomial-free explicit card-set replay, brute24 inner
permutations and720 charts on tiny fixtures, independent source RNG/maps,
all auxiliary subsets, scores and any returned complete bijective chart and
permutations, gate, configuration and hashes. Preserve old failed methods.
Record exact code/input/parameter/truth/result hashes and ledger; run verifier.
