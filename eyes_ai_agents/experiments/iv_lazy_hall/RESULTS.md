# N203: joint lazy-Hall solver passes soundness/runtime, fails source recovery gate

All four fresh joint unknown-u/G/A source fits stop UNKNOWN_ITERATIONCAP after
5000 learned cuts each, around15..16seconds. No key is returned; no actual Eyes
job is run. This is NOT a120second timeout, completed impossibility search or
cipher-family exclusion. No Noita mechanism, plaintext or language is established.

## New representation and sound cuts

The N188 IV/common83reset/non-top emit-swap-arbitrary82reserve model remains
unchanged. The master contains only membership bits M and one selected initial
top Z[u], conditional observed positives, inactive dummy membership and exact
row-cardinality constraints. It has no permutation-edge variables or initially
materialized full recurrence. A candidate table is completed by N202 signature
matching; failed matching adds a constraint on changeable membership bits.

Exact cap30 per row is WLOG for compatibility decision under support<=30:
enlarge any valid A to30 among82 non-dummy labels. Its generated M preserves
all observed positives and has exactly30 entries per row. This does not preserve
the identity/minimum size of every individual key or prove a historical30-symbol
alphabet. All cycle types remain allowed.

For a candidate head u and a Hall shortage |S|>|N|, every valid matching must
use some edge from S to outside N. For each such edge, choose its FIRST current
mismatching time. A valid changed table must make at least one selected pair
equal. Cached equality variables use four-clause equivalence definitions; the
learned clause is guarded by -Z[u], so it cannot exclude another initial head.
It does not exclude all partial keys merely because one fixed table failed.

At full size, the initial master has7553 named variables,63828 ordinary clauses
and181 native cardinality constraints, all independently hashed/recomputed.
The solver uses only plain MiniCard.solve, with no limited-budget/conf_budget
API, phase hints, restarts supplied by this code or key assumptions.

## Fresh unknown-key capability results

| View | Outcome | Learned cuts | Final named variables | Elapsed seconds | Heads visited |
|---|---|---:|---:|---:|---:|
| Source203001 | UNKNOWN_ITERATIONCAP | 5000 | 16475 | 15.051 | 3 |
| Related global203101 | UNKNOWN_ITERATIONCAP | 5000 | 15842 | 14.546 | 2 |
| Source203002 | UNKNOWN_ITERATIONCAP | 5000 | 15916 | 16.287 | 2 |
| Related global203102 | UNKNOWN_ITERATIONCAP | 5000 | 16290 | 15.217 | 2 |

All workers exit0 cleanly and are reaped. The unchanged parent process policy
allows120seconds including startup/encoding/solves/cuts/output, but the separate
5000-cut bound stops these fits well before that wall limit. No budget extension,
retry, replacement source, alternate cut or suffix-based rescue is performed.
All four receive the same frozen method and limits regardless of earlier failure.

No run visits its supplied generator's true initial head. That is an observed
coverage limitation, not proof this head is uniquely required or the only search
bottleneck. Other heads might admit alternate compatible keys. A fair all-head
schedule is a distinct future method to calibrate, not an outcome claimed here.
Related globals are not independent source replications. Uniform independent
selectors are synthetic calibration choices, not established Noita properties.

## Verification

Before native fitting,108 tiny Hall cuts are checked against7056 valid-key
admissions spanning ALL heads/permutations/exact-cap supports at n2..4,T1..3;
1602 padding fixtures and all8 equality truth assignments pass a separate
independent checker. Other-head guards and selected-head soundness are distinct
checks. At full size the planted source keys satisfy every initial master;
all learned cuts preserve them (for other selected heads via the guard).

Runtime checks pass zero-budget/no launch, spin/nativePHP30->29 timeout with
parent kill/reap and SOLVE_ENTER,64Boolean,128signed-card fixed assignments and
32tiny joint cipher cases. The tiny oracle gives17SAT/15UNSAT with all returned
keys physically replayed. Tiny oracle exclusions do not make native full UNSAT
claims trustworthy; full native UNSAT would remain UNSAT_UNVERIFIED.

Independent audit reconstructs2054 physical source body cells and source RNG,
global views, job prefixes, exact base hashes, runtime binary hashes and all
complete trace entries:20152 candidates and20135 Hall cuts (including the batch).
It verifies candidate dummy/count/observed constraints, exact Hall neighborhoods,
first mismatches, equality-cache identities/new definitions and guarded clauses.
There is no claim of independently replaying every previously learned native
clause on every intermediate candidate. Final SAT admission would require a
separate physical key replay; no full key exists here to admit.

Wrong guard/equality/source fixtures fail. A separate negative audit exercises
actual job-identity and trace-receipt rejection through the process verifier;
the main audit's additional simple job-hash inequality is not counted as an
equivalent full damaged-job run. All stdout/stderr/process/result/code/input
hashes are retained. Producer, independent proof checker and final audit exit0.

Sole full1036-cell data/corpus.json remains unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Jobs contain only original full[0:floor(2*n/3)) prefixes,9IV+679body cells;
348suffix cells are excluded and unused because no full key was returned.
Coordinates zero-based/header-inclusive/half-open, body t=fullpos-1. All actual
data were previously exposed; no actual lazy-master job is generated/fitted.
No source truth/head hints occur in fitter job payloads.

This establishes soundness of the new lazy representation and its failure at
the frozen5000-cut recovery gate, not full capability. The next method should
address limited head coverage or stronger membership coordination before actual
fits. Source recovery failure leaves the puzzle unsolved and the goal active.

Commands: uv run --no-project python -X utf8 -B followed by proof.py,
check_proof.py, prepare.py, run.py, check.py, negative_checks.py in this directory.
