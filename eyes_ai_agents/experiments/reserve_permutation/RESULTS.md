# N49 — full arbitrary-reserve formulation and encoding independently validated

**The physical deck, token-membership formulation and Boolean encoding agree
on all frozen validation checks.** This is model/encoding/supplied-key validation
only: ZERO unknown full-sized key searches, native solver calls, Noita CNF
builds, target/control fits or language fits. No compatibility or exclusion
result for Noita is claimed, and no historical key/plaintext is recovered.

## Broader model and exact reformulation

Common unknown83card reset/top H; nonzero selector from one global set S of
size<=26; swap with top, emit, apply ONEarbitrary reserve permutation R fixing
output0; ordinary first cells. All reserve cycle partitions are allowed, unlike
N47's uniform strides or N48's1+81type. No header exception, extra update,
panel-local dictionary or supplied plaintext equality is introduced.

For fixed H, raw outputs determine token ownership. If q maps initial tokens
to physical reserve positions, define F=q^-1Rq and A=q^-1(S). Every observed
token b at time t requires F^t(b)inA, F bijective, |A|<=26. Conversely a complete
solution reconstructs a physical key using canonical initial `[H]+sorted(non-H
labels)`, R(q(b))=q(F(b)), S=q(A). This fixes only a position-labeling gauge,
not a historical numerical initial deck or plaintext alphabet.

The exact membership recurrence C[t+1,b]=C[t,F(b)] plus one-hot F rows/columns,
at-most-cap C[0] and every source occurrence unit is encoded without language,
clock exceptions or symmetry exclusions. A deterministic threshold network
handles the cardinality bound. Its auxiliary equivalence and unique values are
tested, not assumed from a favorable planted assignment.

## Complete frozen validation work

| Check | Actual verified work |
|---|---:|
| Degree5corpora / Hhypotheses |64 /320 |
| Physical initial-reserve-order/base geometry keys |184,320 |
| Admitted H / direct forbidden-first-top H |180 /140 |
| Admitted Fpermutations |4,320 |
| Tiny complete A/C/CNFassignments |69,120 |
| Satisfying tiny assignments |84 |
| Exhaustive Boolean P/Cprimary assignments |134,144 |
| Local counter-gate truth rows |16 |
| Counter inputs with uniquely forced auxiliaries |44 |
| Malformed-key/encoding negatives |5 |
| Fresh full-size supplied keys / full label renamings |16 /16 |

All64degree5corpora test every H, all4!initial reserve orders and all4!bases.
Minimum selector-support cardinality histograms match the F-only formulation
with EXACT24-fold q-gauge multiplicity, not just agreement on a feasible answer.
Every admitted Fconstructs and replays a canonical physical key, including
those whose required support exceeds cap2. All16A subsets (including over-cap
negatives) then compare actual CNF truth with literal membership/cap conditions.
Forbidden Hbranches cover the analytically impossible3360F hypotheses; they
are not silently discarded or reported as successful model evaluations.

Boolean tests exhaust ALL matrices, including nonpermutations, and all Ctables
for m2/T2 and m3/T1 at every cap0..m. The four-clause threshold gate is checked
over all16truth rows. Independent unit propagation fixes every auxiliary from
each input vector before applying the final bound, then detects precisely the
over-cap inputs. Invalid permutation, recurrence, counter, missing occurrence
and wrong physical-key fixtures all fail as required.

## Full-sized known keys are validation, not recovered keys

Sixteen new SHA256-domain-separated plants use arbitrary common reserve bases,
random initial decks and26active nonzero ranks. All serialized initial/selector
pair hashes differ from prior N41/N42/N44/N45/N46/N47/N48keys and one another;
actual full key hashes also bind R. All input/truth is generated BEFORE key
checks, without replacement. No unknown-key fitter or native solver is called.

Every supplied key maps q/R/S to F/A and back to a canonical physical key,
replaying all1036synthetic cells. Both full and688prefix occurrence constraints
hold. Each prefix CNF is streamed, hashed and evaluated under the true complete
P/C/counter assignment; the separate checker independently rebuilds it.

| Each full supplied-key prefix CNF | Count |
|---|---:|
| Variables, including2324counter auxiliaries |16,510 |
| Clauses |1,764,783 |
| Literals |4,758,849 |
| Exact DIMACSbytes |31,844,302 |
| Violated clauses |0 |

Across16plants,28,236,528full-size clauses are independently reconstructed and
validated. Clauses are streamed, not retained as a giant solver dependency.
Exact clause/variable/literal/byte counts and ordered DIMACSSHA256are recorded
per plant. No actual SAT-runtime capability or budget enforcement follows.

Actual full raw coverages, without resampling:

```text
83,82,81,82,83,75,82,83,75,83,78,76,82,80,81,82
```

Incomplete raw coverage is expected when random reserve cycles contain no
active position. These plants require supplied-key correctness, NOT unknown
full-key recovery or full raw coverage. Entirely unobserved inactive cycles
can be structurally unidentified from ciphertext; do not convert their known
truth into recovery evidence. All26active selector positions are nevertheless
used in these prefixes. N50's separate future recovery plants deliberately
activate every base orbit and retain a separate full-coverage gate.

Sixteen global label renamings transport H/F/A and every ownership occurrence,
then reconstruct/replay all1036synthetic outputs again. These are deterministic
invariances, not statistical controls or independent Noita replications.

## Independent audit coverage and corpus boundary

The checker imports no producer/CNFbuilder. It derives inverse token attachment,
uses literal permutation powers and position-table physical mechanics, rebuilds
conjugation and all raw occurrences, and separately constructs the exact variable/
clause layout. Counter auxiliaries use direct prefix counts rather than the
producer's recurrence. Unit propagation uses a distinct implementation. Every
tiny histogram, primary valuation, full stream and negative fixture is checked.

The analysis corpus remains solely unchanged `data/corpus.json`, all1036cells,
SHA256`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates zero-based/header-inclusive/half-open. Lengths,688prefix/348suffix
counts and the unchanged16N44context/count/equality/copy/no-double controls
are checked for integrity ONLY. No target token constraints, CNF, parameter
selection, suffix calculation or key fit are built. The target has already
been exposed; no blind prediction claim is made.

## Reproduce, binding and next authorization

```text
uv run --no-project python -B experiments/reserve_permutation/run.py
uv run --no-project python -B experiments/reserve_permutation/check.py
uv run --no-project python -B verify.py
```

Original result/audit writers refuse overwriting. All source/key/base/corpus/
control/code/protocol/CNFhashes and coordinate conventions are bound. No old
workspace framework is an executable dependency. Target key/hash remain null.

- Result SHA256: `5a6dc8b3678fd1c4b3515dab59e8553e638a9f3d94c8cc531fc0e0597974d5d9`.
- Independent audit SHA256: `d8dc34d71952db3fad9570ee7d7b1547e5d3e32049f3ac824c0e46c8efe17ead`.

After the reviewed N49ledger addition and ledger-only manifest update,
`verify.py` passes14tests/24pinned files/63scoped entries. This verifies baseline
consistency, not a recovered key, native runtime budget or historical meaning.

This validates a route to FULL mechanical-key constraints across arbitrary
reserve cycle types, not another narrow Noita exclusion. A separate N50protocol
now specifies joint unknown-H encoding, actual parent-process deadline policy,
runtime/tiny checks and fresh exact structural-recovery gates before any target
fit. Native conflict budgets remain unvalidated here; N31's unrelated historical
shared-keystream INVALID_TEST remains unchanged and is not deck evidence.

Historical mechanism/key, independently meaningful complete nine-panel text
and distinguishing solution validation remain NOT ACHIEVED. The full active
goal is unchanged; a correct formulation is not a solution or a recovered key.
