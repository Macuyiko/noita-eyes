# N139: explicit per-plaintext hold-array recovery fails frozen node gate

First fresh synthetic key: UNKNOWN_NODE_CAP at exactly100000visited nodes,
100049valid cell transitions,94437rejected states. No key or suffix prediction.
The deepest retained assignment consumes16of688training cells, spread across
panels as[1,1,2,2,1,3,2,2,2]. Prefix contains all83raw labels, so this failure
is not caused by missing-label coverage. The remaining3original and4conjugate
fits are UNRUN under the frozen first-failure gate. No actual Eyes fitting.

The node cap, NOT a time limit, stopped this search:0.3363034worker seconds,
0.4532914parent seconds, normal exit0/reaped. The120worker/180parent wall caps
and2000000cell cap did not bind. It would be misleading to describe this as
two minutes of unsuccessful computation or as evidence no longer search can
work. The result is failure of the exact registered100000-node recovery gate,
not general infeasibility, solver incapability at all budgets, or cipher exclusion.
No retries, extra nodes or seed changes altered this outcome.

Model is an explicit NEW LOCAL completion of the incomplete N137 community
proposal.57active slots A plus26per-code holds H contain all83distinct labels.
Abstract code p in0..25 emits A[p], swaps it with H[p], rotates all57active slots
left1; holds do not rotate. Unknown arbitrary shared initial permutation resets
for all panels. All first cells ordinary. The31extra active positions, fixed
code window/partition/step and reset are OUR hypotheses, not creator information
or the published Array's complete semantics. Codes are not established letters.
This is outside N138's single-hold equivalence, but that does not favor it.

The inverse for a supplied state looks for c in A[0:26], obtains p and applies
the same update. It rejects held/out-of-window symbols. Emitted symbols enter
nonrotating holds, structurally preventing adjacent equal outputs. Fresh code
streams are iid uniform0..25; no retry/conditioning/English was used. They do
not reproduce every special repeated context in the actual corpus. Failure on
them does not show a solver using such special contexts would fail on Eyes.

Recovery keeps each panel's state as a permutation of initial-slot tokens and
one shared partial q mapping raw symbols to initial slots. Assigned frontier
symbols advance deterministically; unassigned frontier domains intersect
available code-position tokens across panels and remove already owned tokens.
The smallest domain branches first, then greatest frontier multiplicity/raw
label; slots ascending. The first complete prefix witness would be frozen,
with unobserved q entries lexicographically filled, before comparing true key
and348withheld codes. No compatible full witness was reached. The recorded
16-cell partial path is compatible ONLY for its consumed cells, not a full key.

Preflight32degree5/K2two-panel cases:120initial permutations each,16SAT and
16INFEASIBLE; every selected tiny witness is valid, without requiring planted
key identity or uniqueness. Zero-node/cell/wall limits return UNKNOWN. Three
invalid/wrong-mechanics fixtures are rejected. Independent check.py imports
no producer: it uses initial-token-to-position tables, opposite to producer's
position-to-token arrays, and checks all3840tiny initial keys. It independently
replays EVERY one of the100000full-sized search nodes, all100049charged cell
transitions and branch selection/counters/best-path digest. It also regenerates
all fresh sources, verifies all8288source/conjugate cells and known-key decode,
and rejects3damaged best-path certificates. This confirms the registered search
behavior; it does not turn its unfinished tree into an exclusion proof.

Audit PASS_INDEPENDENT_ARRAY_SOURCE_ORACLES_AND_COMPLETE_BOUNDED_REPLAY.
Hashes for exact input/key-bearing sources, producer/protocol/runtime executable,
corpus and audit are in bindings.json, plant0_result.json and audit.json.
Commands: uv run --no-project python -X utf8 -B
experiments/array_hold_recovery/run.py prepare, run.py run, and check.py.
No native optimizer, historical framework or foreign code dependency.

Full sole actual corpus data/corpus.json unchanged,1036symbols/hash
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
688prefix[0:floor(2*n/3)),348suffix[cut:n); zero-based/header-inclusive/half-open.
Actual data previously exposed; synthetic cases generated after protocol freeze.
Four raw-label conjugacies preserve every repeat and are invariance positives,
not independent samples or statistical negatives; none was fitted. No key,
language, meaningful plaintext, historical mechanism or solution established.

The verified bottleneck is very early initial-slot branching under this method,
not a discovered contradiction. Further work needs stronger inference about
those choices, or independently motivated construction evidence. A separately
justified budget study would remain a NEW experiment; it could not rewrite
this frozen gate or justify an exclusion from unfinished search.
