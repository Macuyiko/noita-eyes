# N62 — periods1–65 excluded in the tested clock family; fifteen periods still UNKNOWN

**No key or plaintext recovered.** Exact certificates exclude68of83periods
under the specified shared-clock/contiguous-window model. Fifteen remain
UNKNOWN, including83. The finite union is therefore NOTexcluded, and neither
are arbitrary time-polynomial clocks overZ83. No surviving period is a compatible
key or a discovered clock.

## Exact model and distinction

One arbitrary bijection qmaps83raw labels ontoZ83. A phase table of lengthp,
shared across panels, satisfies

```text
(q(c_m[t])+K[t mod p])mod83 in[0:30).
```

All first symbols ordinary, common reset, no per-panel phase, language, source,
plaintext equality or chosen wheel ordering. EVERYp1..83was frozen and tested,
not selected from outputs. This periodicity is a hypothesis, not construction
evidence. N61's free-phase UNKNOWNand N31/N32failures remain unchanged.

Fold every688prefix cell exactly once into named virtual constraint rows whose
columns are ORIGINALzero-based residues modp. Virtual rows do not replace the
1036cell corpus. N61's immutable degree/common-neighborhood/two-anchor/Hall
necessary test applies, with4000matching calls PERperiod, unchanged roots and
one-pass rule. A logically equivalent early-degree path avoids allocating the
expensive distance tables, without changing bound/cap/budget. All64tiny cases
match the unmodified primitive's assessments exactly.

## Canonical exact outcomes

| Periods | Result |
|---|---|
|1..63|EXCLUDED_DEGREE, each with59distinct original-coordinate neighbor witnesses|
|64,65|EXCLUDED_TWO_ANCHOR_HALL, complete41distance covers;29matching calls each|
|67,68,70|EXCLUDED_DEGREE|
|66,69,71..83|UNKNOWN_SURVIVES_HALL|

Thus all periods1..65are excluded, plus67/68/70. The exact surviving list is:

```text
66,69,71,72,73,74,75,76,77,78,79,80,81,82,83
```

This is only a necessary lower bound of66on a pure periodic phase key WITHIN
this family. No actual period is identified, and periods over83were not tested.
The two additional Hall exclusions use root60/other0atp64and root26/other0atp65;
each includes every distance1..41, not a timeout or unsuccessful key search.

The canonical scan uses40182matching calls across all83periods. None reaches
4000per period. Matching witnesses for the fifteen survivors satisfy only
local necessary constraints, not every residue-window constraint simultaneously.
No q/phase table, plaintext alphabet or characters are inferred from them.

## Important non-results

-Period83SURVIVES. Although every function of tmod83and every polynomial over
 Z83ofANYdegree lies in that periodic member, this experiment does NOTexclude
 those generators. The all-polynomial corollary would require period83to reject.
-The aggregate status is `UNKNOWN_PERIODS_REMAIN`, not ALL_PERIODS_EXCLUDED.
 Missing or UNKNOWNperiods cannot be silently dropped from the union.
-An autonomous permutation clock with a small cycle is covered only UNDERthe
 same fixed q/window/common-reset assumptions. No general hidden-state bound
 for Noita is claimed. Transients, feedback, per-panel phases, longer periods,
 noncontiguous carrier support and different header/readings are outside scope.
-No source, language, letter mapping or meaningful nine-panel plaintext is
 established. Period pruning is not a historical mechanism/key recovery.

## Matched controls and finite accounting

All16same N44controls also have UNKNOWNperiods. They preserve named panel/split
histograms, within-panel equality patterns, no doubles and all534N15pinned
context values. Each receives all83periods at the same4000call rule, not a
source-selected subset. No control score rank or significance claim is made.
Control survivor counts range4..17; every control retains83. Some have fewer
surviving periods than the canonical fifteen, so pruning is not a positive
clock signal.

Across1target+16controls, all1411period tests complete:

| Outcome / verified item | Count |
|---|---:|
|Exact degree rejections|1183|
|Complete anchor/static/Hall rejections|21|
|UNKNOWNsurvivors|207|
|Original-coordinate degree-certificate edges|69797|
|Matching calls|559038|
|Valid Hall sets in those calls|124100|
|Valid relaxation assignments|434938|
|Static anchor-distance rejects|146367|

The largest per-period SCANcall count is2726, below4000. No budget/timeout is
used as an exclusion. Every phase model/case/degree certificate has an original
source-coordinate or literal matching witness; repeated edges/windows are not
independent statistical replications.

## Proof gates and supplied-key limits

-64tiny n5fixtures exhaust7680qpermutations and all5possible phases PERresidue.
 Compatible full q/table keys are counted exactly by FACTORIZATIONover residues,
 not claimed to have been explicitly enumerated as every phase tuple. The
 fixtures total2720compatible q/table keys:32infeasible cases excluded(30degree,
 2anchor)and32compatible cases UNKNOWN. No survivor is promoted to compatibility
 of the full-size target.
-The frozen boundary A=B=[0,1,2],L2has all120qcompatible with free per-position
 phases but NONEwith period1. This checks genuine time coupling, not a renamed
 free-phase constraint.
-32fresh full1036cell periodic positives pass at their supplied periods
 [2,3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,
  59,61,67,71,73,79,81,82,83,1,4,8,16,32,64,80].
 All33152physical cells replay with K[t%p], every true folded qgauge survives,
 and81662positive matching calls remain below the per-test cap.
-These are KNOWNkey proof/replay gates, not ciphertext-only key recovery or
 language. Numeric plaintext slots are chosen uniformly while excluding at
 mostone slot that would repeat the previous raw output. No retry or key/
 coverage replacement. Full raw coverage30..83is preserved; p1naturally uses
 at most30symbols, and all83matching variables are still retained.
-Seven new negatives reject wrong residue origin, missing/duplicate source
 cells, wrong phase reuse, invalid original-coordinate edge, missing period
 coverage and UNKNOWNpromoted to an exclusion. N61's fixed primitive/budget
 checks remain hash-bound, not silently repaired.

The32positive tests plus1411scan tests produce1443gzipartifacts,
37443738bytes in this environment. Timed producer/literal-check/artifact loops
are87.938759seconds for positives and600.989262seconds for scans, not pure
optimizer/native-kernel timings. There were no execution failures, budget
exhaustions or input replacements.

## Independent audit and fixed-scope guard

The independent checker imports no N62producer. It reconstructs residue columns
directly from original(panel,t), verifies every prefix cell occurs exactly
once in the virtual layout, regenerates tiny/full keys and controls, and checks
every original-coordinate degree witness, Hall set, relaxation assignment,
period coverage, source hash, true gauge and call budget. It reuses N61's
separate literal set/phase proof checker, not its producer or matching optimizer.
It does not claim independent replay of every internal augmenting operation.

A PRE-OUTCOMEcode review added `scope_audit.py`without modifying the frozen
producer/checker: parameterized proof validity must also bind full-size payloads
to the preregistered n83/L30and4000calls. This separate guard checks all1443
full-size artifacts,64tiny scopes and all period/table indices, with3additional
negatives for wrong cap, wheel size and budget. It supplements, not replaces,
the source-certificate audit. Neither checker is independent human review.

Both audits pass. Original producer JSONremains byte-preserved with its
audit-pending status; separate completed artifacts supply verification. No
model/root/cap/header/period/schedule/gate change followed evaluation.

## Bindings, coordinates and reproduction

- Sole full analysis corpus:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Preflight: `f320eff209c3cd07ff9051b74f8069388676230d311f7759b46bc34bf9fc4108`.
- Original result: `caf28a299c20fb5f8776b95c9521988409dc71190027f3fd2f155c72d146ab0c`.
- Original-coordinate certificate audit:
  `25989f26ae5fb11241269d89be3cb59570664bc073eb97962d532bc1b1617f7e`.
- Fixed-model scope audit:
  `1a95945453c61b44cf4e6348e66b47dcce393cf712a1deeafd58a894cd8f6636`.

Exact protocol/code/primitive/source/control/q/K/p/plain/raw/artifact hashes
are retained. No Internet acquisition, language fit, full cipher-key fit, native
solver or old-workspace executable dependency. The many coordinate matchings
are RELAXATIONwitnesses only. The actual unknown q/K/pis not recovered.

All original positions zero-based/header-inclusive/half-open. Residue indices
and virtual-row offsets are separately named; no silently truncated/replaced
corpus. All1036cells loaded unchanged,688prefix cells constrained,348suffix
cells unconstrained by this test. Integrity/control construction uses full-data
hashes/counts. All target/source data were exposed before; no untouched
historical holdout or plaintext prediction is claimed.

```text
uv run --no-project python -B experiments/periodic_clock/run.py --preflight
uv run --no-project python -B experiments/periodic_clock/run.py
uv run --no-project python -B experiments/periodic_clock/check.py
uv run --no-project python -B experiments/periodic_clock/scope_audit.py
uv run --no-project python -B verify.py
```

Original writers refuse overwrite; no original N61/N31/N32result is rewritten.

After the reviewed N62ledger entry and ledger-only manifest update,
`verify.py`passes14tests,24hash-pinned files and76scoped ledger entries.
This verifies baseline integrity/scope, not the full solving objective.

## Full-goal checklist

| Requirement | Evidence/state |
|---|---|
|Actual complete mechanism/key|NOTrecovered; fifteen periodic families and the broad free-phase family remain UNKNOWN.|
|Meaningful complete plaintext/language|NOTestablished; no letter decoding.|
|Independent distinguishing solution validation|NOTachieved; all matched controls also retain periods.|

The complete solving goal stays active. Exact exclusions of68periods do not
substitute for the required actual mechanism, key and meaningful all-nine text.
