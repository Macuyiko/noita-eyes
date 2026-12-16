# N61 — stronger exact clock constraints still UNKNOWN

**No key or plaintext recovered; no cipher exclusion.** The unchanged shared-
clock family survives the new two-anchor Hall relaxation on Noita, all16matched
controls and all32supplied-key positives. Some individual candidate distances
are excluded exactly, but no anchor loses every possible distance.

## Exact family and new constraints

Same N30/N31/N32model: one arbitrary shared permutation qof83raw labels,
arbitrary synchronous phase K[t]shared across panels, with
(q(c_m[t])+K[t])mod83in[0:30). All first symbols ordinary. No plaintext-alignment
hypothesis, resource language, per-panel phase, header omission, changed cap
or new keystream generator. N31's invalid conflict limit and N32's failed
prediction gates remain unchanged.

New necessary constraints use co-column CLOSEDneighborhoods. Each neighbor of
ulies within29positions of q(u); common-neighbor labels need distinct slots
in the intersection of the two radius29balls. After pinning root0and another
label at distance d, intersect every variable's allowed domains and literal
column-window projections, then require a perfect matching of ALL83labels to
coordinates. An infeasible case supplies a Hall set with too few allowed slots.

`DERIVATION.md` proves the common-neighbor bound, window projection, rotation/
reflection symmetry and crucial quantifier limit. A matching is only a full
permutation satisfying the RELAXATION; other pair/column constraints are ignored.
It is NOTa verified compatible clock key. No matchings across different anchors
are combined into a purported key or meaningful text.

## Canonical result

All1036canonical cells are loaded unchanged. Only firstfloor(2n/3)per panel,
688cells, define constraints/root;348suffix cells are unused by this analysis.
Full-data integrity hashes and the already-frozen N44controls' construction
still include suffix information. All target values were historically exposed.

The deterministic maximum-degree root is raw label26, degree55, as N30reported.
Test all82other labels, each with distances1..41, in the fixed order:

| Canonical cases | Count |
|---|---:|
|Total independent anchor/distance cases|3362|
|Static distance/degree/common-neighbor rejection|660|
|Exact Hall-rejected cases|437|
|Surviving RELAXATIONmatchings|2265|
|Actual matching calls|2702|
|Call budget|4000|

Each of the82anchors retains15..41distances. Thus the result is
`UNKNOWN_SURVIVES_HALL`. The437Hall certificates are new necessary restrictions
under THISmodel, not observed wheel distances. They do not establish existence,
uniqueness or recovery of one globally compatible qor K. Phase/prediction/
letter identifiability is not tested or supplied by these witnesses.

All16same N44count/context/equality-preserving controls also survive. They use
2660..2726matching calls and have309..1084Hall-rejected cases, but every anchor
still has a matching. No control rank, pvalue or positive evidence for a clock
mechanism is claimed. Every dataset has the same root rule, constraints, budget,
case ordering and stop criterion; no iterative refinement/new root/extra anchor
or full-model fit was added after this outcome.

## Complete finite accounting

Across32fresh positives,1canonical target and16matched controls:

| Verified full-size case outcome | Count |
|---|---:|
|All anchor/distance cases|164738|
|Static rejects|28348|
|Bipartite matching calls|136390|
|Valid Hall sets|15268|
|Valid relaxation assignments|121122|

All49datasets complete below the4000call bound; none hit a budget or timeout.
The call guard executes BEFOREeach matching, unlike a requested native solver
limit. No native solver/conflict-time-limit claim exists here. Every explicit
call/case is saved in49gzipJSONtranscripts (8144383bytes in this environment).
Producer search, immediate literal witness validation and artifact writing
total136.824856seconds; this is not claimed as pure optimizer/kernel time.

The canonical instrumented matching visit count is8084766. Visit totals are
checked arithmetically and against n^2per-call bounds, NOTby independently
replaying every internal augmentation operation. Exact call budgets and all
mathematical witnesses/certificates are independently checked.

## Calibration and recovery boundary

-64tiny fixtures compare against ALL7680qpermutations and literal per-column
  phase options:26degree exclusions,3complete anchor/static-distance exclusions,
 35UNKNOWNsurvivors. All29exclusions are impossible under the full oracle; the
 35survivors happen to be compatible in these fixtures, not a completeness theorem.
-The frozen n5/L2triangle survives N30's degree bound but is excluded by the
  new common-neighborhood capacity. This is exact scope-specific sensitivity,
  not a target exclusion or support for a cipher.
-128arbitrary small domain matrices exhaust124160assignments:92perfect-matching
  fixtures and36Hall-negative fixtures. All literal witnesses agree.
-32domain-separated full1036cell positives use known q/Kand uniform plaintext
  POSITIONS0..29, not meaningful language. No coverage/key/carrier replacement.
  Every known true rotation/reflection gauge remains allowed; all32survive.
  These are supplied-key proof checks, NOTunknown-key recovery gates.
-Budgets0/1/7on the frozen empty graph give UNKNOWN_BUDGETat exactly0/1/7calls;
  budget8completes with UNKNOWN_SURVIVES_HALL. No partial run becomes an exclusion.
-16transported global raw-label/qconjugations retain true-key domain membership.
  They are model invariances, not independent nulls.
-Six negative fixtures reject a false Hall union, bad matching, omitted
  variable, wrong reflection, relaxation-as-full-key promotion and bad input hash.

The unchanged16N44controls preserve named panel/prefix/suffix histograms,
within-panel equality patterns, no doubles and all534pinned N15context values.
Producer uses the previously verified N60control helper; the independent N61
checker regenerates controls separately and compares N58metadata hashes. All
constraint construction still uses ONLYtheir prefixes. This is not an untouched
historical evaluation split or proof that every possible context is preserved.

## Independent audit and limitations

The checker imports NOproducer. It builds source-column sets, circular balls
and phase projections directly, regenerates sources/keys/controls and checks
EVERYsaved full-size SATrelaxation assignment/Hall set/static distance. It checks
all required distance coverage, statuses, call budgets, transcript hashes,
known true gauges, tiny full-model and matching oracles and negative fixtures.

A complete anchor-distance rejection would be a scoped exclusion with no need
to trust the matching optimizer. No such rejection occurs on any full dataset.
Passing tiny tests and all positive keys do NOTprove that Noita is compatible,
that its language is known, or that a witness decodes it. Checked matchings
remain local necessary-condition witnesses. Auditors are separate same-agent
code, not independent human review.

No preflight/producer/audit execution failures occurred. Original result status
remains audit-pending and byte-preserved; the separate completed audit supplies
verification without rewriting its content or earlier experiments.

## Binding and reproduction

- Sole analysis corpus SHA256:
  `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
- Preflight: `491c1dedeb5634324115f877c06546cd59ad7f01a358ea363a6077522c778d05`.
- Original result: `90b5ec7464853c2bc1a1f402722eb2591dad32b77915dfc7992a536eef25b516`.
- Independent audit: `f166f23f3f8b45f06bbb5a345ccc7ef574ef96b6ae2877183fdedccde5fa0ab8`.

Exact protocol/code/input/control/graph/positive q/K/plain/raw hashes and EVERY
case witness are retained. Synthetic plaintexts are numeric slot positions;
no language/source/letter model was used. No HTTPrequest or old workspace
executable dependency. Coordinate convention is zero-based/header-inclusive/
half-open. Unobserved variables, if any in a positive prefix, still occupy
their own slots in the ALL83variable matching problem.

```text
uv run --no-project python -B experiments/clock_hall/run.py --preflight
uv run --no-project python -B experiments/clock_hall/run.py
uv run --no-project python -B experiments/clock_hall/check.py
uv run --no-project python -B verify.py
```

Writers refuse overwrite. Full clock-key fits, language fits and native solver
calls are zero; the many full-coordinate MATCHINGSare fitted witnesses for a
relaxation only, not evidence of a compatible complete cipher.

After the reviewed N61ledger addition and ledger-only manifest update,
`verify.py`passes14tests,24hash-pinned files and75scoped ledger entries.
This verifies baseline consistency, not the full solving objective.

## Full-goal checklist

| Requirement | Current evidence |
|---|---|
|Actual complete mechanism/key|NOTrecovered; clock family still UNKNOWNeven for compatibility.|
|Meaningful complete nine-panel plaintext|NOTestablished; no letter/word decoding.|
|Independent distinguishing solution validation|NOTachieved; all matched controls survive too.|

The full goal stays active. N30's coarse bound, N31's invalid budget and N32's
failed predictions remain unchanged; no UNKNOWNis converted into an exclusion,
compatible full key, or success by post-evaluation refinement.
