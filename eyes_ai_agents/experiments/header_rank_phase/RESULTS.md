# N179: compact header-rank-phase encoding verified; native decision gate unrun

The new model is not excluded or established. Source/actual/control decision
fits are ALLUNRUN because native runtime validation failed. A separate pure
Python audit verifies the logical encoding, tiny oracles and supplied known-key
assignments. It does not turn failed executable preflights into clean passes.
No q, support, plaintext or historical mechanism is recovered for the Eyes.

Model: first raw symbol h sets phase q(h), with unknown shared permutation q.
Body code p at body index t is q(c)-q(h)-t mod83; all codes must lie in one
unknown S of size<=37. Zero allowed. Gauge q(0)=0; no language, crib or plaintext
identity supplied. This q(header) phase is outside N168's numeric-header-affine
scope and inside the wider free-panel-phase family. Earlier exclusions and
failed blind-recovery tests remain unchanged.

SEMANTICS.md proves a factorization: one-hot Q assigns raw labels to ranks;
support indicators U are shared; per-panel B shifts U by the selected header
rank. Occurrence clauses then use Q=>B without enumerating every rank pair at
every occurrence. At the frozen prefix shape,24365 Boolean variables/227273
clauses replace4677631 direct occurrence rank-pair clauses. These are encoding
counts, not an actual solved-CNF claim. The actual CNF was not generated.

A normalized q/support specification has at most 488.128330 bits of combinatorial parameters (82! choices times the number of subsets of83 of size<=37). Complete algorithm/header/clock/selection specification costs are additional; a character translation is not provided. No shorter-fit or historical-identification claim follows.

Known-key checks:2 newly generated arbitrary circular-deck sources(K26/37),
seeds179001/179002, plus equivalent global relabelings179101/179102. All2054
original body cells physically replay; related views are not independent samples.
Each supplied source key [q,S] has a recorded exact hash. Truth is explicitly
supplied to construct auxiliary assignments; this is NOT native decision
calibration or recovered keys. Four known-prefix CNFs each satisfy every clause
under supplied key/auxiliary values:909092 literal-clause checks total.
The planned four source decision fits and four target/control fits remain unrun.

Independent pure-Python checker imports no encoding/native solver/worker. It
reconstructs every known CNF byte from the mathematical schema, validates source
RNG/keys/conjugate gauges and circular replay, and checks96 tiny cases against
exhaustive anchored rank permutations/support unions. It verifies all18784 tiny
schema clauses' hashes, and independently exhausts auxiliary assignments for124
small counter input vectors/3574 trials. Three damaged key/assignment/CNF-hash
artifacts fail. This does not establish native search capability at83 symbols.

The original native preflight internally tested764 counter assignments,96tiny
cases and44 RUP proofs, printed a PASS artifact, then its invocation exited1.
Tiny44 proof traces were NOTretained and are NOTreplayed by the independent audit;
their UNSAT classifications are checked instead by exhaustive finite oracles.
The original protocol bytes are restored by exact pre-recorded SHA256, with only
the later labelled runtime additions removed; original preflight/program/worker
remain preserved. No original failure is rewritten into a successful invocation.

Runtime investigation: an independent parent supervisor records native child
returncode3221226505(hexC0000409) even after a trivial SAT result and END print.
No precise native fault cause is established from this numeric code. Some
ordinary-call/nonunit-UNSAT controls exit0. A separately preserved plain-call
preflight also prints its test artifact then exits1. Switching to a persistent
venv resolves disappearing ephemeral launcher paths but not the native failure.
The intermediate proposed ordinary-call fix was insufficient; PREFLIGHT_STOP.md
supersedes that proposal. Never force exit0 or admit a nonzero decision here.

A single preflight-only check of documented python-sat1.9.dev19 reproduces the
root-unit/limited SAT failures; its nonunit UNSAT proof control exits0. This
version was not adopted for a source/actual fit. Original1.9.dev17 Glucose3
binary SHA256 a71abb7099171f9a77d70e4e66b495719cb6ef33b23b9b740e4cf648c8063249.
The separately probed1.9.dev19 binary SHA256 is a307a205c0f5f2d5c5dbc8ebd7d207804a290880ac8cfc2b8d4c699ee4be4105.

Three direct ephemeral-path probes failed before Python and are not native
test executions. All runtime errors remain separate from the encoding and
the ciphertext hypothesis. No source false-UNSAT, target compatibility witness,
target exclusion, actual DRUP proof, suffix prediction or language fit exists.
The standalone RUP proof-verifier path is implemented but unvalidated at the
actual problem scale. No solve-budget extension, old-key/oracle hint, changed
support cap, performance retuning after data evaluation or suffix rescue.

Sole data/corpus.json retains all1036 actual cells. Only its lengths/hash are
used to prepare supplied source fixtures. Planned actual fit would use original
full[1:floor(2*n/3))679 and unused348suffix, body b=fullpos-1; no boundary reset.
Coordinates zero-based/header-inclusive/half-open. All actual data were already
exposed. No actualcipher fits, language/meaning/source claim or solution.
Official PySAT documentation was consulted only for runtime API, and published
packages installed as tooling; no third-party cipher repository was executed,
no game execution or external contact. This backend issue does not by itself
block the overall puzzle goal or exclude a model. It prevents this particular
planned decision search from supporting a result.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 94cd28c4984868f575c18749b2e584a83f636ab48b10e16b7df43baf685db9ea |
| PROTOCOL.initial.md | 3d0e8e36a2ff31972fd36e7edf25dc371cccfc2035294b6a22c9e2986bbeb3ed |
| SEMANTICS.md | d05139c5cef572757ee674b602316d3d75f8454f8f05b85859223135a4efee26 |
| PREFLIGHT_STOP.md | e15b9e83e7afd380b353f1680c816a68a171aa772b24c275b91e2e1802768135 |
| encoding.py | 0408cf78c628ccb119e245d97d443d44c58285b79874ff85ff7fbea21ebfee92 |
| rup.py | 09ac3892892d4874fb978657ee44e1f832a4922801e8ecacac99670c01b4ef74 |
| worker.py | 0b09abe0e5816abf3ac60a4a06ad430f64398027ce07e4eea901c55b2cc92848 |
| worker_limited_failure.py | 596b1223789319c535f2db4713181eb3c27cc91ab923a8f4482c122d9d619cd2 |
| preflight.py | 0c49f75469751c511510ff8251a42cec136c607547fa51fb5f8eece19b7de8aa |
| preflight.json | facbef48fbcc66a716361e6c9038a933970dea8b7ea154ab54ffbe183d331440 |
| preflight_plain.py | 1303a97e678b958e3ab56b3b1e4051a29fdb7528679775bb445bfe0def83febc |
| preflight_plain.json | 8c4cfda6d4a003920bd7eb9871696b8095072abacdf37a8c32099fcf6032fe63 |
| PREFLIGHT_EXIT_FAILURE.json | 99804e082c5e749b866a3af14ddbd1835aec63610a1ba12fb87694ca8e8e5a41 |
| INTERRUPT_RESOLUTION.json | af6ab627e892331c6f483ec60bb980b1041a51e34a7c37645784d1a506dac54a |
| probe_supervisor.py | 8713359245f2bbc4431a0a4794694e4e47516b8fbd639073c7a1e911b0efe774 |
| supervisor_probe.json | 148d398dabf0d2af14537ba2a23b7a21eebb7893b0079e3dcaa8998f2d8f891d |
| probe_supervisor_matrix.py | 23e2790fe376b8ddf9b2f2bb454e03ad57ccdabbcddc25b3ac17b089b24c375c |
| supervisor_matrix.json | 7caa6cba607e0425823ed8749c372cda7cd8a1f2c349c07e72e556df80fadd2b |
| probe_fixed_package.py | e79ff3ea613869695353126e8edafa0928026e338a3154967a4b2a68d93e1f8d |
| fixed_package_probe.json | 15d1de4b3766941ddb8db192b3b0ff10db11b7a6bf47c459ca33bd798f50566f |
| prepare_known.py | bf82fe7f82ff907e45820c95218e4158bd6b2fcbe7b093cb60f703ff3ff4b02d |
| known_inputs.json | 133b9b225ecb3b2e80553cc0aa0215ea8fbb5d4ec4c294217e0f2a599fc6a01b |
| check.py | 6d6bc8d433410bec246192cd05137306a4a721e6b53e8ea6a7113b2628ec0bb5 |
| audit.json | 7030c4089eb989b3d3613bca241036a6de33be9488aae3559919ef241fbece96 |
| fixed_dependency.json | d9b46f9fb2755b530239441c9df5b2ce44824a03b2df26774396f42aeaa45ddc |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
