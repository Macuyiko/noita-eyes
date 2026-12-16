# Seven output-determined states need at least56 deterministic selectors

**Exact conditional exclusion:** under N799's complete-state output clock and
universal no-double premises, seven states cannot fit the observed transitions
with at most55 deterministic input selectors. This holds both with all first
symbols included and when all nine first symbols are excluded.

Combined with N799, a clock with at most55 selectors needs **at least8 states**.
This is a necessary bound for this subclass, not a recovered machine, plaintext,
language, historical state count or character alphabet.

## Model and new capacity condition

After output c, the entire state is h(c), taking at most7 values. Adjacent output
repeats are universally forbidden for every legal input sequence, not merely
absent in this sample. Hence state h(c) cannot emit c. All plaintext/input words
and resets remain unspecified; no passage equalities or language are imposed.

If c->d occurs, state h(c) must emit d. Grouping predecessor labels into one
state therefore requires the union of all their observed successors to be
available there. A deterministic alphabet of M input selectors can produce at
most M different outputs from any one complete state. The new necessary model
introduces availability A[s,d], with:

```
h(c) == s and observed c -> d  =>  A[s,d]
h(d) == s                     =>  not A[s,d]
sum_d A[s,d] <= M               for every state s
```

No selector names, state-specific readout tables, full cipher completion, or
common reset are fitted. First emitted symbols have no constrained predecessor
state; omitting that requirement weakens the test and cannot create a false
exclusion. A SAT partition would only be necessary compatibility.

The fixed thresholds37/45/55 were stated before evaluation. They are selector
caps, not assumptions about26letters or a37-character plaintext. Homophonic or
tokenized inputs may use more selectors than text characters. Additional hidden
memory, nondeterministic readouts or context restrictions outside the complete
state leave this model.

## Recovery calibration

Two fresh seven-state sources800000/1 use the full nine-panel length profile,
balanced hidden h classes and37 distinct outputs per state, all outside that
state's own output class. Each plaintext selector uniquely determines an output
in its state. Update state to h(output). These are locally stream-decodable
deterministic ciphers with universal no-doubles; their fixed-input internal
state transitions are not required to be permutations.

The fitter receives only source ciphertext. Both unknown-state partitions are
found at every threshold, without hints or supplied h. The recovered partitions
are compatibility witnesses, not recovery of the original input symbols or
readout table. Independent given-key forward/decode checks cover2072 cells.

| Threshold | Source800000 seconds | Source800001 seconds |
|---:|---:|---:|
|37|0.066|0.146|
|45|0.062|0.079|
|55|0.010|0.009|

Every threshold passes its two-source gate and proceeds unchanged to actual
full/body cases, one20-second call per case, up to16 independent processes.

## Actual exact results

| Selector cap | Full | Seconds | Body-only | Seconds |
|---:|---|---:|---|---:|
|37|CHECKED UNSAT|0.127|CHECKED UNSAT|0.125|
|45|CHECKED UNSAT|0.983|CHECKED UNSAT|1.221|
|55|CHECKED UNSAT|2.700|CHECKED UNSAT|3.516|

All calls perform actual search, reporting2837..51863 conflicts on actual
instances; no UNKNOWN or timeout is used as an exclusion. Pure presolve time
is not separately measured. Every saved native proof is independently verified
by drat-trim, taking0.24..2.54seconds. Producer and auditor exit0.

Thus any seven-state assignment needs at least56 available outputs in some
state, and at least56 deterministic input selectors. This is a lower bound,
not the exact optimal alphabet. The previously found N799 seven-colorings
have maximum union sizes63(full)/62(body), but were not optimized for capacity.
No new threshold was fitted or selected after these results.

## Independent complete-formula audit

The unary prefix counter encodes the exact predicate: number of available
outputs among the first i labels is at least j. Its recurrence is
`S[i,j] = S[i-1,j] OR (A[i-1] AND S[i-1,j-1])`; final threshold M+1 is false.
The independent auditor regenerates all Boolean variables/clauses using closed
index formulas, checks the recurrence on all16 Boolean assignments and80 small
counter inputs, and constructs complete counter assignments for the known
source h under each cap. All known source assignments satisfy every clause.

It separately replays24 tiny exhaustive state-partition/capacity oracles,
validates every source SAT assignment and readout union, verifies clique and
first-use color normalization, and checks all six external proof certificates.
Exact corpus, source keys/inputs, program, CNF, model and proof hashes are saved.

N770controls770000/1 have exactly the same directed transition sets, including
the explicit body variant. The auditor verifies equality. They therefore
define identical problems, not independent evidence or statistical separation.
The source controls have known constructional structure, not matched hardness.

## Scope

This extends N799's clock bound by a deterministic readout-capacity requirement;
it is distinct from N512's equality-tied multi-state readout-table problem.
No PT ties, cribs, language, per-input state permutations or common initial
state are needed for the exclusion. Arbitrary additional memory remains open.
Seven colors alone were not enough to establish a small usable readout.

All1036 sole-corpus cells were loaded, using1027 full within-panel transitions
or1018 after removing nine first cells. No cross-panel joins or substituted
analysis fixtures. All actual data previously exposed; no blind holdout,
ciphertext prediction, p-value or target-specific statistical claim.
Coordinates zero-based/header-inclusive; stated intervals half-open.
Corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.

Audit retained artifacts:
`uv.exe run --no-project python -B experiments/output_clock_capacity/check.py`.
Producer run.py uses python-sat1.9.dev22 and intentionally overwrites artifacts
if rerun. No old-workspace executable dependency.
