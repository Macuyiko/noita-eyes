# N187: complete prefix contradiction for the cap30 IV rotating-reserve model

The independent certificates exclude BOTH surviving stride representatives
for ALL83 initial tops. Together with N183's stride0/41 capacity bounds and
its unit-scaling proof, this excludes all82 fixed reserve strides in the
specified IV-first/common-reset/non-top-selector model with support<=30.
This is a conditional model exclusion, not a Noita solution or a general
deck-cipher, language, homophony or first-cell-function exclusion.

## Exact scope

Common arbitrary83-card initial deck C, unknown u=C[0]. The first raw h swaps
to top without rotation and is treated as IV (identity allowed). Every body
operation selects one non-top physical rank from a shared set of at most30
ranks, emits/swaps it with top, then rotates the82-card reserve by fixed a.
All panels reset C. No plaintext, letter map, language, crib or alignment is
assumed. More than30 selectors, other state updates or IV handling, noncommon
reset/stride and other glyph readings remain outside this exclusion.

N183's proved token reduction gives selector residue q(x_u[t])+a*t mod82,
where q bijects all82 non-u token labels to initial reserve positions. N187
tests full q and support feasibility, not a small-token relaxation. A common
coordinate translation fixes the selected anchor q=0 without loss; unit
coordinate scaling makes all40 unit strides equivalent to1 and all40 even
nonzero/non41 strides equivalent to2. Modulus82 is composite, so these two
classes cannot be merged. N183 handles the single strides0 and41 separately.

The sole corpus is data/corpus.json, all1036 symbols. Search uses679 prefix
body cells full[1:floor(2*n/3)), t=fullpos-1; zero-based/header-inclusive/
half-open, cuts computed on original lengths.348 suffix cells are not fitted
or needed for the contradictions. Full ownership streams are continuous
and hashed. All actual data had previously been exposed; this is retrospective
deduction, not a blind target forecast.

## Resource-scale calibration

This is a separately frozen budget experiment with BYTEIDENTICAL N186 search
and audit_core. The old1m-test gate cost under half a second, motivating a
larger allowance under the user's time authorization. N184/N185/N186 failed
gates remain failures and their target jobs UNRUN. They are not retroactively
relabelled. N187 has fresh seeds and its own all-four source gate.

Each branch receives100m attempted ranks,1m states,60 wall seconds checked
at state entry; anchor counts1 and used-rank attempts count. Serialization
and independent checking are outside search time. No retry/extension after
evaluation. Every actual/control branch has the same limits.

Fresh sources187001(a1),187002(a2), related global views187101/187102 use
random83 decks,30 selectors, random IVs and iid uniform selector choices at
the original nine lengths. ALL FOUR return verified full-prefix q/support
witnesses, passing the gate before any actual/control fit. Stride1 uses26897
tests per view,88 states. Stride2 uses4510083/5075391 tests,25182/26991 states,
about1.269/1.696 search seconds. Related views are not independent source
replications. Calibration is conditional on supplied true u and mechanical
source model; it does not establish general unknown-head/historical recovery.
Selected key and supplied generator key hashes, exactness/suffix diagnostics
are retained in inputs/audit. Source suffix is checked only after key freeze.

Stride1's selected normalized key equals supplied truth. Stride2's literal q/S
does not: a POSTFREEZE diagnostic finds the selected even token positions
unchanged and odd positions shifted30, with the support shifted the same way,
in both related views. This is a symmetry of the two disjoint reserve orbits:
even shifts within each parity commute with adding2 at every time, preserve
bijectivity and support size, and transport the decoded selectors accordingly.
All four frozen source keys admit348/348 suffix selectors. This explanatory
gauge check is not an exact-literal-key claim, new fit, source-gate repair,
uniqueness result or Noita evidence; see source_gauge_note.json.

## Complete searches and proof checking

| Dataset | Prefix branch results | Rank tests | Closed nodes checked |
|---|---|---:|---:|
| Actual | 166 UNSAT | 29835456 | 262449 |
| N182 joint0 | 166 UNSAT | 29501470 | 267314 |
| N182 joint1 | 166 UNSAT | 24230018 | 232816 |
| N183 global relabeling | 166 UNSAT | 30032666 | 261352 |

All664 actual/control jobs finish with complete roots: zero UNKNOWN, SAT,
timeouts or unrun branches. Maximum branch tests527261. All668 search jobs
including4 source fits report41.63834 aggregate search seconds, excluding
proof output and audits. Resource limits were the same even though actual
contradictions happened to require fewer tests than positive source keys.

Matched controls preserve the previously audited raw/base/conditional
per-split counts, pinned contexts and equality/history structure. The global
view transports labels/initial tops. Their contradictions supply no p-value,
language identification or independent replication; the exclusion comes from
the actual complete logical certificates, not comparative control performance.

The independent checker reconstructs ownership without N174 codec, source RNG
and2054 physical source body cells. It imports neither search nor producer.
At every retained proof node it recomputes all possible rank values with
literal sets, including each omitted capacity-infeasible value. Child rank
coverage is exact, child R/U/support states must match, every root matches
the full anchored input and every complete UNSAT DAG node is root-reachable.
All1023931 actual/control closed nodes and52021 source closed subproof nodes
are checked. Source SAT keys are full bijections with exact support unions.

The two-bin predicate uses ALL remaining tokens, including richness0, and is
only a necessary geometric prune. Its independent allocation checks cover
20608 capacity fixtures and50 tiny geometry cases/3964344 full q assignments,
with9 tiny closed nodes. These reused fixtures are verification coverage,
not new independent research samples. Zero/one-test interruption checks and
damaged key, missing-branch, input and false-capacity certificates are retained
as negative checks. The audit records their exact count. Search counters and
timings are consistency-checked, not independently replayed increment by
increment. Logical certificates, not counter assertions, support UNSAT.

Producer and final checker terminal outcomes and exact artifact bindings are
recorded with the registration receipt. Every compressed job is individually
hashed in report/audit; inputs binds corpus/prerequisite/code/protocol hashes.
No installed game/old executable framework execution, network calls or external
messages were needed. Puzzle remains UNSOLVED.

Commands:

```
uv run --no-project python -X utf8 -B experiments/iv_reserve_budget/run.py
uv run --no-project python -X utf8 -B experiments/iv_reserve_budget/check.py
```
