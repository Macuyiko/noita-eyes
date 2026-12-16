# Constructive five-state full-corpus feasibility

N785 proves<=4states impossible under universal no-adjacent-output repetition
and local decodability, even without alphabet cap/word ties/reset. This does
not prove5sufficient. Test the first remaining state count constructively.

Model: exactly5states,37inputs, common reset0, locally injective per-state
37-entry readout, one full state permutation per input, output before update,
and universal avoidance of adjacent repeated outputs. All1036raw outputs,
including position0, ordinary. No language, crib, input ties or clock imposed.
Use the exact N785 regular entry/exit decoder reduction with H=5,K=37,Q=83;
pin the small helper file. No old workspace code/framework dependency.

Each used(state,ciphertext)edge has one destination. Every state has37outgoing
and37incomingedges, and emitting c must lead to a state without c available.
Regular bipartite edge-coloring yields37full input permutations and readout
tables. No arbitrary padding (which could break universal no-repeat).
This is exact37-code feasibility, not all alphabet sizes<=37.

Two sources seeds786000/786001:37distinct random derangements of5states;
partition185readout cells into83groups, each with distinct entry states and
no overlap between its entry/destination states. Start with17/17/17/16/16
constant-destination groups, then20000fixed-budget compatible cell swaps
to mix destinations and inputs without changing the property. Assign83labels.
Generate iid37-code inputs over the exact9panel lengths, without output
rejection. Require both fixed sources cover83labels; otherwise record fixture
failure and stop, not select new seeds. Keys withheld during search.

Budget: source0,source1,actual,N759control0, each CP-SAT120seconds/16workers,
seed786,no hints/restarts. Target/control run only after both unknown-key source
recoveries return complete replayable keys. Same per-case budget, progress
logs, presolve/search times, branches/conflicts. Stop after these four cases;
no unchanged longer runs. Source recovery means ANY compatible full key, not
historical source-key identity. Controls preserve relevant repeated/bigram
structure but sources are not hardness-matched; no significance claim.

SAT: construct the first returned complete key; freeze it. Independently
decode and reverse replay all1036symbols, check all5*37*37valid adjacent input
pairs, readout injectivity, input permutations and edge-coloring identity.
Then descriptively compare frozen decoded input codes at H3 and H5: no fitting
or replacing the key to make these match. These raw-window input equalities
are optional hypotheses and not required by this model. A finite-state table
of this general form is not automatically perfectly isomorphic. A witness
is compatibility only; no alphabet names, meaningful plaintext, predictive
identity or solution follows. Native UNSAT uncertified; UNKNOWN excludes nothing.

All target cells exposed; full-corpus fitting, no holdout/prediction. Synthetic
fixtures and controls are separately named and never analysis-corpus substitutes.
Sole target data/corpus.json, coordinates zero-based/header-inclusive/half-open.
Hash exact input/source keys/native keys/helper/code/results/logs; register
and run baseline verification after independent key audit.
