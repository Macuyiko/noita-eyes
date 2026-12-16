# N184: full token-position / selector-support feasibility

Frozen before generating new sources or searching actual token placements.
N183 mechanics audit must pass with its saved hashes before these jobs run.
Model exactly N183: shared unknown83-card reset C/top u; first raw h swaps to
top as IV without rotation; body emits non-top selector, swaps, then reserve
rotates stride a. At most30 global selector ranks; no language or letter map.
N183 excludes a=0,41. Unit scaling reduces remaining strides to a=1 or2.

Question: does a common bijection q from all82 non-u tokens to reserve ranks
0..81 exist with union {q(x_u[t])+a*t mod82} of size<=30? This is the FULL
prefix feasibility question, not an eight-token relaxation. A complete checked
UNSAT root excludes exactly that (u,a) branch. SAT means compatibility only;
UNKNOWN/timeouts and incomplete subproofs exclude nothing. No extra orbit
capacity predicate or change to the cap after evaluation.

Input data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 loaded. Bounds/search only679 cells full[1:floor(2*n/3)); body t=fullpos-1,
zero-based/header-inclusive/half-open. Full state streams are computed continuously
and hashed, not fitted on suffix348. All actual data previously exposed.

Algorithm: precompute translated token-time masks. Anchor the first token in
decreasing richness, occurrence count, raw label order at q=0 (global shift
gauge). At each state try the first four unassigned tokens in that order,
choose the one with fewest currently allowed ranks, first on ties. Reject used
ranks and unions>30. Try branches in increasing union size then rank. Memoize
only completed failed states. Retain full postorder proof DAG, including partial
closed nodes on UNKNOWN/SAT. All82 tokens remain in the bijection, even unused.

Per branch limits: 1000000 candidate-rank tests INCLUDING used-rank tests;
15000 states; 5 wall seconds checked at state entry. Anchor is one rank test.
First exhausted limit stops UNKNOWN. No retry, extra seed, longer deadline,
alternate anchor, subset or suffix repair. Same budget for sources and controls.
Exact counters and reason retained; wall cap is a safety limit, not solver work.

Preflight: 48 seeded arbitrary pattern cases over moduli4,5,6, caps1..n-1,
compare all n! bijections and independent proof checking. Include a specified
nontrivial injectivity obstruction: modulus3, patterns [{0,1},{0,2},{0,1}],
cap2. Budget0/1 handling and three damaged certificates must be rejected.
These test the decision algorithm, independent of Noita model.

Fresh mechanical sources: seeds184001 (a1),184002 (a2), random initial C,
30 distinct selectors, original nine lengths, random IVs, iid uniform selector
choices. Include global relabelings184101/184102. Before actual search ALL FOUR
must yield a valid full-prefix q/support witness within the same branch budget
at the supplied true u. This is decision calibration, NOT blind top recovery
or historical/exact planted-key recovery. Worker receives only derived prefix
patterns and generic limits, not C, true q or S. No conditioning, discarded
seeds or postfail replacement. Freeze witness before suffix membership review.

After that gate: four datasets, actual, first TWO N182 joint matched controls,
and the N183 fixed global relabeling. ALL83 u and BOTH a1/a2 per dataset =664
jobs. Controls inherit N183 audited raw/conditional counts, pinned contexts,
equality-history preservation. All get same fitting/selection limits, not
p-values or independent replications. No aggregate exclusion if any branch
UNKNOWN or SAT. If source gate fails all actual/control jobs remain UNRUN.

Independent checker imports no producer/search/codec. Reconstruct ownership
streams and source physical outputs; enumerate allowed ranks with literal sets;
check every retained proof node, child state, complete branch coverage, root,
SAT q bijection and exact support. Check all hashes, coordinates, input ordering,
resource caps, gate and jobs. Source suffix replay/membership is descriptive
only and never upgrades a spurious SAT witness to recovered historical key.

Pre-fit correction: initial invocation exited1 at StopIteration while selecting
a nonempty branch for the damaged-certificate fixture. The specified modulus3
case is UNSAT but MRV detects an empty domain at root, so it has no such branch.
No source inputs or target fits had been generated. Keep that original case;
add modulus5 patterns [{0,4},{3,4},{3,4},{0},{0}], cap2, a reflected N166
injectivity fixture. It forces a nonempty branch before failure. This changes
only adversarial test coverage (50 instead of49 cases). Original producer
is retained as run_before_fixture_fix.py; no model/search/budget change.
