# A no-repeat locally decodable machine needs at least five states

**Proof-verified conditional lower bound, independent of input alphabet size,
reset or plaintext equalities.** No mechanism, key, plaintext or language is
recovered. Five states are not proved sufficient.

The premise is a deterministic locally decodable finite-state encoder that
**guarantees** no adjacent identical output for every allowed input pair.
Observed zero adjacent repeats does not establish that premise. If avoidance
comes from the actual text or extra input restrictions, this bound does not
apply without including that context in the machine state.

## The necessary condition

For each output label c, let D_c be the states at which c is available.
Every observed c makes D_c nonempty. After emitting c the decoder must move
outside D_c, otherwise c could immediately be emitted again by an allowed
input. Thus D_c is proper. If the next observed output is d, the next state
belongs to D_d and not D_c:

    for every observed c -> d: D_d \ D_c is nonempty.

With at most four states there are only14nonempty proper domains, represented
as subsets of{0,1,2,3}. A smaller machine embeds in the same necessary model.
Assign one domain to each of the83observed labels and impose the displayed
condition for every directed bigram. This implication needs no shared reset,
input permutation,37-code cap, chronology fit, word tie or claimed language.

## Independently verified contradiction

The full corpus has850directed bigram types. Removing raw position0 from each
panel leaves843types over1027body symbols. **Both domain assignments are
impossible**, with independently verified UNSAT proofs.

| Explicit scope | Variables | Clauses | DRUP lines | Emit seconds | Verify seconds |
|---|---:|---:|---:|---:|---:|
| All1036symbols |1162|50136|551941|13.865|21.153|
| Raw[1:) bodies only |1162|49786|773423|22.343|32.205|

The first-symbol sensitivity means position0 need not be ordinary output for
the lower bound. It uses the full source corpus with that omission explicitly
named; it never substitutes a shorter analysis corpus. All coordinates remain
zero-based/header-inclusive/half-open, and all target data were previously
exposed. The two proofs overlap and are not independent statistical replications.

The CNF uses one-hot variables for the14domains. Each bigram forbids every
ordered pair with D_d subseteq D_c. cap_free_check.py independently enumerates
domains using Python sets, regenerates every CNF clause without importing the
producer or a solver, checks input identity, and verifies proof receipts and
hashes. The pinned local drat-trim executable verifies both proofs; its logs
report zero RAT lemmas in the proof cores. Source keys provide constructive
positive-domain checks. Audits PASS for full and body-only variants.

## Original full37-input experiment and preserved failures

The initially registered model was stronger: exactly four states and37input
codes, common reset, locally injective outputs, reversible input permutations,
all raw outputs ordinary, universal no-adjacent-repeat. Two full physical sources
were generated before inference, without rejecting input pairs, using all83
labels and full1036lengths. With their keys hidden, CP-SAT recovered complete
compatible keys. Independent forward decoding, backward permutation replay and
all4*37*37possible adjacent input pairs verify each returned key.

| Case | CP-SAT status | Seconds | Search starts | Branches | Conflicts |
|---|---|---:|---:|---:|---:|
| source0 |OPTIMAL|0.948|0.50|121099|7393|
| source1 |OPTIMAL|0.900|0.53|116659|4144|
| actual |INFEASIBLE|0.908|0.63|113469|1609|
| control |INFEASIBLE|0.925|0.62|115055|2565|

Each used16workers,seed785,120s cap, no key hints/restarts; all passed presolve
and started search. Control is the frozen N759seed759000 preserving histograms,
bigrams/openings/copied paths/H3. Its domain proof formula is identical to the
actual one; its rejection is not independent evidence or a significance claim.
The physical sources validate feasibility inference, not historical source-key
identification or a probability model for the target.

An intermediate necessary availability model with per-state cap37 was natively
INFEASIBLE for actual/control in19.084/15.823s. Its unary-counter proof encoding
timed out in both120s jobs; the reporting step then failed on absent proof-check
logs. Those timeouts remain UNKNOWN and supply no exclusion. FAILURES.md and
failed_proof_receipt.json preserve them. The later capacity-free one-hot proof
has a separate declared plan and result; it does not rewrite those failures.

The original full-model native findings are not independently certified by
their own proof traces. Instead the separately certified weaker domain
contradiction is sufficient for their stated four-state universal-no-repeat
scope, and additionally removes their reset, alphabet and header premises.

## Interpretation

This closes the raw<=4-state branch under the universal avoidance premise
without trusting any isomorph as plaintext. It does not exclude small machines
with five or more states, rules driven by more hidden memory, or mechanisms
whose input/text choices cause the observed absence of doubles. A fitted key
would still need independent predictive/semantic evidence to solve the puzzle.

All exact source/returned keys and inputs are retained; manifest.json records
their canonical hashes and execution artifacts. Proof/result/checker hashes
are in cap_free_proof_result.json, body_proof_result.json and their audits.
Old workspace unused. No external communication or language search.

Reproduce native discovery with `uv.exe run --no-project --with
ortools==9.15.6755 python -B experiments/four_state_raw/run.py`. The independent
key audit is `check.py`; proof audits are `cap_free_check.py` and the same with
`--body` (standard library only). Baseline verification is separate from these
experiment claims.
