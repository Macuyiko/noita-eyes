# N205: whole-column cuts are sound; full-size recovery still fails

All four fresh joint unknown-u/G/A source views time out at120seconds without
a key. Whole-column constraints fix N204's limited temporal linkage, but do not
pass the recovery gate. No actual Eyes fit or cipher-family exclusion is made;
no Noita mechanism, key, language or plaintext is established.

## Stronger lazy condition

The N203/N204 IV/common83reset/non-top emit-swap/arbitrary82reserve/support<=30
model, exact-cap decision padding, base M/Z, native backend, fair plain-assumption
schedule and120second parent deadline remain unchanged. Each failed matching
now introduces cached enable variables E[x,y] for ALL escaping edges of the
Hall witness. E implies equality M[t+1,x]=M[t,y] for EVERY time t, using two
clauses per time. Reverse implication is deliberately absent.

The guarded Hall clause requires at least one enabled escaping edge. Soundness:
any full matching must send some tail in S outside its smaller old neighbor set N.
Assign E true for all genuinely equal whole columns; that edge satisfies the
cut and all enable implications. Other heads satisfy -Z[u]. Thus every valid
G/M has an extension, without rejecting all tables because one table failed.
This is stronger than requiring only one selected mismatching bit to change.

## Fresh capability results

| View | Queries entered | Complete cuts | Enabled-edge variables created | Result |
|---|---:|---:|---:|---|
| Source205001 | 4740 | 4739 | 6557 | UNKNOWN_TIMEOUT |
| Related global205101 | 4735 | 4734 | 6557 | UNKNOWN_TIMEOUT |
| Source205002 | 4738 | 4737 | 6557 | UNKNOWN_TIMEOUT |
| Related global205102 | 4726 | 4725 | 6557 | UNKNOWN_TIMEOUT |

Every view visits all83 heads and makes57 queries at its planted generator head.
No full-source head is retired. No50000-query bound is reached. Each base has
7553 variables/63828 clauses/181native cards. Complete recorded cuts add6557
edge enables and1167146 temporal-link clauses PER view, reaching14110 named
variables. These links cover every time for each enabled edge; they do not
unconditionally assert that every such edge is in a permutation.

Parent elapsed times120.017030/120.012046/120.002177/120.005043seconds total
480.036295seconds. All children are intentionally killed and reaped. Final
complete stages are QUERY_ENTER with a pending native call. Native stats are
UNAVAILABLE, not0. No incomplete final bytes are discarded. No key or suffix
prediction exists to admit. Related globals are not independent samples;
numeric scheduling need not transport their internal paths.

## Post-run cut inventory

| View | Singleton tail / zero neighbors | Other Hall cuts |
|---|---:|---:|
| Source205001 | 4626 | 113 |
| Related global205101 | 4630 | 104 |
| Source205002 | 4557 | 180 |
| Related global205102 | 4603 | 122 |

All recorded (head,S,N) cuts are distinct. Singleton/zero-neighbor cases say
only that this tail needs at least one possible successor. They dominate these
runs (about96..98%), out of6806 possible guarded row-existence conditions.
Their repeated discovery is overhead that could instead be addressed by
front-loading necessary row/column nonemptiness constraints. This is a proposed
next representation change, not demonstrated recovery or a causal performance
proof. Absence of duplicate cuts does not independently replay every previous
native clause on every intermediate candidate. No frozen fit was changed.

## Verification

Before native fitting,108 finite Hall cuts are checked against7056 valid-key
admissions spanning all heads/permutations/exact-cap supports at n2..4,T1..3.
336 complete enable-link truth fixtures include self edges and full time columns.
Independent proof receipt agrees. Exact-cap padding/base proof is reused byte
exactly from N203; it is not counted as fresh evidence or a historical alphabet.

Fresh runtime tests pass zero/no launch, spin/nativePHP30->29 forced-true plain
assumption timeout with kill/reap,64Boolean,128signed-card and32tiny cipher cases.
The independent tiny oracle gives17SAT/15UNSAT; returned tiny keys physically
replay. No native limited-budget API is used. Native false/UNSAT without proof
would remain unverified rather than a cipher exclusion.

Independent streaming audit imports only earlier INDEPENDENT semantic helpers,
not the producer/solver. It reconstructs2054 physical source body cells, RNG,
global views/job cuts and exact base hashes. It verifies all19086 query entries,
19010 candidates,18993 Hall cuts and4669604 newly generated link clauses across
batch+full jobs. Every query's active-head order/assumption/return, candidate
head/count/dummy/observed positive, exact Hall neighborhood, edge-cache ID,
ALL temporal-link clause hashes and guarded clause are checked. All source
keys remain admissible, including selected-true-head cuts. No claim is made to
replay every old native clause on every intermediate model.

Schedule/assumption/guard/link-hash fixtures are rejected; separate job-identity
and trace-hash corruptions are rejected. A separate inventory confirms no
duplicate Hall sets. Producer/audit/negative/inventory checks exit0. Hashes for
exact sources/keys/code/runtime/inputs/traces/proofs are in their receipts.
Full workers exit by intentional timeout, not successful clean solver completion.

Sole full1036-cell data/corpus.json is unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Only originalfull[0:floor(2*n/3)) prefixes enter jobs:9IV+679body cells.
348suffix cells are excluded/unused. Coordinates zero-based/header-inclusive/
half-open, body t=fullpos-1. Actual data were previously exposed, but no actual
master was generated or fitted. Failed source gate stays failed; earlier gates
are not repaired by this new representation. Puzzle remains unsolved.

Further work needs stronger initial propagation, another identifying constraint,
or an explicitly exploratory candidate-generation protocol that preserves this
failed calibration and never treats its unproved native negatives as exclusions.

Commands: uv run --no-project python -X utf8 -B followed by proof.py,
check_proof.py, prepare.py, run.py, check.py, negative_checks.py, cut_profile.py.
