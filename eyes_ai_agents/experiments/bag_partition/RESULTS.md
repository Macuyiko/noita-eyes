# N169: complete prefix partitions found; frozen suffix consistency fails

The actual prefix admits an explicit partition of all83 raw labels into20
shuffle-bag homophone pools, under either first-symbol policy. This proves
prefix compatibility for this model at cap30. It does not recover plaintext,
establish homophones, minimize the pool count, or establish full-corpus model
compatibility. Both frozen witnesses fail on the reserved suffixes.

This is a different algorithm/question from N120: direct joint partition search
rather than exhaustive enumeration of every valid pool followed by a count dual.
N120's incomplete family enumeration remains incomplete; its scope/results are
unchanged. The new witness resolves the prefix existence question at cap30,
not the old enumeration/maximum-pool question or full-corpus feasibility.

Model: static disjoint pools, without-replacement draws, arbitrary permutation
each refill, arbitrary initial partial round independently per panel/pool.
No letter identities, alignment, language, numerical alphabet order, fixed
pool size or no-double guarantee is assumed. Singletons are allowed.

| Case | First cell | Found pools | Suffix duplicate violations /348 draws |
|---|---|---:|---:|
| plant0 | included | 9 | 111 |
| plant1 | included | 13 | 99 |
| plant2 | external | 8 | 124 |
| plant3 | external | 11 | 105 |
| target_h0 | included | 20 | 129 |
| global_h0 | included | 20 | 129 |
| matched_h0 | included | 22 | 126 |
| target_h1 | external | 20 | 128 |
| global_h1 | external | 20 | 128 |
| matched_h1 | external | 22 | 123 |

For each returned partition, the smallest admissible initial partial length
for each panel/pool was fixed by the prefix, under the rule frozen before
generation/search. The checker then streamed the original suffix using those
same phases. Each counted violation is a second occurrence of the same raw
label within one projected pool block. This tests bag consistency; it predicts
neither a particular next ciphertext symbol nor an unknown plaintext letter.
The first actual failure is E1 full[73]raw74 under both header policies.
Failure rejects each selected partition/phase witness, not every phase or all
possible model keys. No alternative phase, partition, cap or full-data refit
was attempted after evaluation.

All four fresh mechanics sources satisfy their generated pools and phases
over the complete messages. The feasibility searches find8/9/11/13pool
alternative prefix partitions instead of their26/30source partitions. None is
the true partition; recovered complete source-pool counts are0/1/0/2. All four
selected alternatives fail suffix consistency (99..124violations). The frozen
gate required checked SAT compatibility, not exact key recovery; all four
passed that limited gate before actual fitting. They do NOT calibrate recovery
or justify interpreting an actual fitted partition as a historical key.

All10 main cases finish along the first84-state path, with no backtracking,
no closed main proof nodes, and no time/state/predicate/query limit. Their
times total less than2seconds, excluding generation, serialization and audit.
Frozen per-case budgets:50000states,200000new pool predicates including3403
pair prechecks,10million total queries,120seconds between-node safety.
Counters/timings are receipts, not independent re-execution of every cache hit.
The independent checker reconstructs the entire first-path selection by
literal admissible pools, degrees and tie rules for all10 witnesses.

The global control is an exact label-renaming invariance, not an independent
negative. The unchanged N44 matched control preserves full prefix/suffix
per-label histograms, pinned contexts, within-panel equality patterns and no
doubles, using per-panel bijections that disagree globally. This also preserves
equality patterns after omitting a first cell; exact body-only per-label count
agreement is not assumed. Both controls receive the same fit/selection budget
under both policies. All produce compatible prefix witnesses and failed frozen
suffixes. Differences in returned pool counts/violations have no calibrated
significance; no p-value or target-versus-control discovery claim is made.

The preflight uses an independent equal-occurrence block-index oracle over
all permitted partitions of34 tiny instances (512 partitions total), including
explicit impossible/ambiguous examples. The separate checker repeats the
partition oracle and validates all32 closed tiny proof nodes with complete
branch coverage, disjointness, remaining-label state and root reachability.
It imports neither solver nor producer. It checks every main partition/phase,
frozen key hash and suffix failure, source RNG/physical draws (4126cells),
control provenance/invariants and artifact/code/input hashes. Damaged actual
pool coverage, phase and proof-status artifacts are independently rejected.

All1036 actual symbols are loaded from data/corpus.json, unchanged. h0 uses
full[0:floor(2*n/3))688prefix cells; h1 uses full[1:floor(2*n/3))679. The original
348suffix cells never enter search. Positions are zero-based, header-inclusive,
half-open; projected bag indices and initial partial lengths are named separately.
Every actual cell was previously exposed, so this is retrospective evaluation.

Commands: run prepare.py, run.py, check.py, register.py in this directory via
uv run --no-project python -X utf8 -B; baseline python -B verify.py afterward.
No external code, game execution, HTTP, language fitting or historical solution.
Next evidence must identify pools beyond permissive prefix feasibility; these
witnesses and this failed selection rule should not become starting facts.

| Artifact | SHA256 |
|---|---|
| PROTOCOL.md | 8ce52ef7110a09e7e4c09e80897de91d2edecc2783d3f522469c920774378307 |
| prepare.py | 4f10d8f0c4e47f3f3f4eda6865f7f2367f1e276ea07ba12a487638b6b32403a2 |
| solve.py | 026ec4f6c37eb32a74e4e0ce97a358c843a98280186f0aba055e124b44db93ef |
| inputs.json | f1b561e24d0b3b2c52401c2723ad727b1526ab3396fd3775a18d185dc21e08f0 |
| run.py | 9711e9efa6087f66fedd4e6f6ec0688226e7e350a358748414f0f5dd85cadad6 |
| preflight.json | 38cb67f2c0855917b251f8b6c7bfd34183d816e24556cc73a503e79f8615dc5d |
| report.json | caf9c5b13356e766a99a1e93c2c30058ce8f380ded27d5cb277144406ee2f048 |
| check.py | 7d8cfca61bbcdaeaa05f4a3f7472e476d20013d399912485ab361d8638fd0eb7 |
| audit.json | e4b739adf3c6e1eebf7c201a2ebdc1e58adf4e09f4eadeb35f6d600ed43f57d8 |
| data/corpus.json | 6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276 |
