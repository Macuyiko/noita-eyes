# N204: fair-head plain-assumption lazy Hall recovery capability

Frozen before generation/native fits. Same N203/N188 model, exact-cap decision
padding, M/Z base, first-mismatch guarded Hall cuts and equality encoding.
These modules and process/validation/proof helpers are copied BYTEidentically.
N203's5000-cut failure stays unchanged, not rescued. No letters/crib/true-head/
edge/cycle hints. All u/G/A unknown.

NEW scheduling: active heads initially0..n-1, pointer0. Each query chooses the
next active head ascending cyclically and calls ONLY plain MiniCard.solve with
the single assumption Z[u]. Log QUERY_ENTER and returned bool before matching.
False marks that head inactive ONLY for compatibility-witness search; any native
exclusion remains UNSAT_UNVERIFIED without proof. None/non-bool is an error,
not false. All heads inactive returns UNSAT_UNVERIFIED. True model must select
the requested head. Hall matching/cut functions unchanged. Cache and solver
remain shared within the fresh dataset worker; no hidden key or previous-run
learned state. No solve_limited/conf_budget/interrupt API (N193 failure avoided
by this explicitly different previously stable plain-assumption path).

Budget: at most50000 QUERIES (not cuts), fresh worker120s parent wall deadline
as N203, includes startup/encoding/native/cuts/output. Each completed query may
add one cut or retire a head or return a key. No inner conflict quantum; one
plain solve can consume the remaining wall budget. Parent kill+reap on timeout.
Nonzero child exit never accepted as SAT. No retry/extension after evaluation.
This raises the auxiliary query allowance from N203's5000-cut15s stop AND changes
scheduling; no causal speed comparison between those two changes is claimed.
The user authorized spending more than60s when warranted; fixed120s limit stays.

Reuse N203 independently checked cut/padding proof BYTEexact; verify all proof/
checker/schema hashes before fitting, not a new proof sample. Runtime pinned
same Python3.11.14/python-sat1.9.dev17 native hashes/process module. Fresh runtime
batch seeds204800/204700/204900: same64Boolean128signedcards32tiny unknown-key
fixtures and allu/G exhaustive oracle. Zero/spin/nativePHP checks same as N203;
PHP now calls plain solve under an already forced true unit assumption, testing
hard native plain-assumption parent timeout. Require entered marker+kill/reap.

Fresh full sources204001/204002, related global views204101/204102, same random
deck/arbitrary reserve/30selectors/randomIV/IIDselector generation and original
nine lengths, no rejected/replaced seed. ALL4 must produce independent physical
prefix witnesses before any actual fits. All4 receive identical120s regardless
of earlier failures. A source pass requires clean exit and u/G/A exact replay;
not true literal key/language/character recovery. Freeze key before348suffix
diagnostic. Actual/control fits remain UNRUN pending separate admission protocol.

Independent checker imports only N203's hash-bound INDEPENDENT functions for
base, cut/source/key semantics; no producer/solver imports. Recompute current
source RNG/jobs/base hashes and master truth. STREAM all complete stdout events,
ignoring+counting incomplete final bytes at timeout. Audit EVERY query's cyclic
active-head order, exact assumption literal, return/head-retirement, candidate
dummy/count/observations and guarded Hall/cached equality cut. All supplied keys
must survive cuts at their true heads as well as other-head guards. Timeouts/
last pending queries not exclusions; missing native stats UNAVAILABLE, not0.
Verify parent runtime/stages/deadline/kill/reap and clean SAT if any. Independent
batch oracle/replay, schedule/assumption/guard/job/trace negative fixtures.

Sole full1036-cell data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
unchanged/all previously exposed. Job prefixes originalfull[0:floor(2*n/3))
9IV+679body,348suffix outside fitting. Coordinates zero-based/header-inclusive/
half-open, t=fullpos-1. No actual Eyes scoring, mechanism, key, language or
plaintext claim from calibration; related global views are not independent.
