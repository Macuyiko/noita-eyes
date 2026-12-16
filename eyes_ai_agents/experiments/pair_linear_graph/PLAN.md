# N686: prospective shared-card graph recovery with exact linear separation

Frozen before fits,2026-11-12. Same conditional13-card unordered-pair readout
78+5 auxiliaries, four corrected trimmed read-head/equal-input hypotheses.
No plaintext, language or mechanism established. All1036 source symbols in
data/corpus.json, previously inspected, raw zero-based/header-inclusive/
half-open coordinates and offsets1..L-1 in the four N682 windows. No holdout
prediction or cipher-history claim. Every returned card action invertible.

Necessary graph model: unknown78 included symbols,22 shared-card neighbors
per included symbol, zero for auxiliaries, inclusion preserved under maps.
Compress adjacency variables by all known pair-of-map-entry equivalences.
Every component larger than5 is necessarily included. This is N614's degree
relaxation, now given global geometry inference rather than accepted as fit.

Fixed separation per returned graph: up to128 NEW claw inequalities, in
lexicographic center/leaves order, deduplicated after relation compression.
For center a and three pairwise nonadjacent neighbors b,c,d, true pair graphs
obey e_ab+e_ac+e_ad-e_bc-e_bd-e_cd<=2: three neighbors cannot all use different
cards of a two-card pair. This proof also covers auxiliary membership.
Next up to16 disjoint-support integer Gram certificates from frozen N685
helper, repeatedly zeroing previously selected rows/columns before the next
proposal. Every vector must have exact negative value on the original graph;
its globally valid inequality2sum vi^2 active_i+2sum vivj adjacency_ij>=0
is added without new Boolean variables. Numerical eigenvalues alone cannot
exclude any graph. Save exact vectors, values, support and rejected candidate.

After separation, acceptance ALWAYS requires explicit complete pair-chart
reconstruction and a vertex permutation for every partial map using frozen
N613 graph.recover/relative. The n4 oracle uses all720 chart assignments to
handle its special triangle/star ambiguity. Replay all edges/classes. If a
graph has no new cuts but fails complete reconstruction, exclude exactly
that graph/inclusion assignment, not other charts. At n>=5 a complete pair
graph's star representation is unique up to card renaming; the frozen
recognizer and exact bipartite lift check are complete for true pair graphs.
No PSD/claw-free graph alone is a witness.

Configuration: ORTools9.15.6755, NumPy2.5.4,16 workers for full-size fits,
seed686, first solution per iteration,600 total wall seconds including model
construction/separation, at most512 candidates, remaining time passed to
each solve, no hints. Save all native logs, search-start times, presolved
sizes, branches/conflicts/model hashes, constraints/cut counts. Native
UNKNOWN/timeouts stop the phase and are not exclusions. Native INFEASIBLE
is not a full-size exclusion without an independent proof. No unchanged
timeout retry. Tiny fixtures may use one worker and10 seconds total each.

Calibration before full-size fits:8 fresh n4/six-pair full-map examples,
four true card-permutation actions and four single-eye-transposition
negatives. Enumerate all720 charts and all24 vertex permutations to check
their true feasibility; verify every returned chart. All added cuts are
checked on known true tiny charts where available. Independent audit verifies
claw patterns/inequality coefficients and every integer Gram value, and all
known truth cuts after fitting (never supplied to fitter).

Fresh source686000 uses frozen N682 random chart/map generator, actual
primary domains26/29/27, stutter three-cycle only as calibration recipe,
no topology repair/resampling. Record component coverage and unknown aux
choices; this is a relative-map fixture, not full encrypted messages.
Require any complete verified source readout before actual fit with identical
600-second settings. Known-chart degree/cut soundness is diagnostic, not
recovery. Failed source gate leaves actual unrun. Source truth is absent
from fitter arguments and all selection decisions.

Independent standard-library audit: tiny exhaustive decisions, raw actual
map extraction, independent source RNG regeneration, every candidate's
degree/inclusion/map invariance, exact separating cuts and prior-cut retention,
true source incidence sum-of-squares, any chart/actions, logs/gate/hashes.
No source/target model changes after evaluation. Save exact input/key-chart/
code/helper/model/result hashes, ledger and run baseline verifier. This is
new sparse linear global-geometry inference, not N615 product-cut or N684
annealing retries; a witness would still mean compatibility only.
