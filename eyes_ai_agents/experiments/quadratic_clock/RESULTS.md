# N63 — exact exclusion of degree-at-most-two shared clocks at cap 30

**No mechanism, historical key, plaintext or language recovered.** The canonical
688-cell prefix excludes every clock in the registered degree-at-most-two model,
for every bijective ordering of the 83 labels. All 16 matched controls also
reject. This removes a specific generator family, not the unresolved free
period-83 table, higher polynomial degrees or the broader eyes puzzle.

## Model and complete finite scope

```text
(q(raw_m[t]) + a*t*t + b*t + c) mod83 in [0:30)
```

Here `q` is one arbitrary shared bijection onto Z83; all panels reset at the
same position, and every first symbol is ordinary. No plaintext equalities,
per-panel clocks, letter map or language assumption is supplied. The generator
and contiguous support are hypotheses, not observed construction evidence.

Absorb `c` into `q`. Reflection `q'=29-q`, `(a',b')=(-a,-b)` covers both signs.
All 3,445 normalized coefficient representatives run in the frozen order:
42 linear/constant cases, then 3,403 nonzero-quadratic cases. They cover all
6,889 original coefficient pairs without selecting a favorable coefficient.
The linear part checks consistency with N27; only the quadratic part is new.

For fixed coefficients, intersect the allowed positions of each raw label
over every prefix occurrence. A perfect matching of these 83 domains is
necessary **and sufficient** for the entire mechanical model. Unlike N61/N62,
this is not another necessary relaxation. An empty-domain or Hall certificate
excludes every `q` at that coefficient; a complete matching would prove
compatibility only, not a recovered historical key. See `DERIVATION.md`.

## Canonical outcome

| Prefix coefficient outcome | Count |
|---|---:|
| EMPTY_DOMAIN | 3,444 |
| HALL_REJECT | 1 |
| COMPATIBLE_MECHANICAL_KEY | 0 |

The Hall rejection is `(a,b)=(0,0)`: 31 distinct raw labels require only 30
positions. Every other representative has an original-coordinate empty-domain
certificate, using two occurrences in 3,404 cases and three in 40 cases.
Every saved empty-domain certificate lies entirely within E1's prefix; this is
a description of the retained proofs, not independent replication or a newly
selected evaluation split. There is one prefix matching call and no full
extension candidates. There are no target suffix rank sets or plaintext ranks
to score: no prefix key exists.

The exclusion is conditional on the stated shared-reset/fixed-wheel/contiguous
support/ordinary-header model. Smaller contiguous windows are included by
embedding them in the cap-30 window. Larger or noncontiguous supports, feedback,
other readings/header policies and different clock families are not excluded.
N62's period-83 UNKNOWN remains unchanged. A general time polynomial can have
degree greater than two; this is **not** an all-polynomial-clock exclusion.

## Controls and equal-budget accounting

The same 16 N44 controls preserve named panel/split counts, within-panel equality
patterns, no adjacent doubles and all 534 pinned context values. They are not
resampled. Each receives all 3,445 coefficient decisions and the same declared
extension rule, just as the target and the synthetic positives do.

Every control also has 3,444 empty-domain rejections and one Hall rejection,
with zero prefix/full keys. Across target and controls that is 58,565 prefix
coefficient decisions: 58,548 empty-domain proofs and 17 Hall proofs. There are
no extension calls for these datasets. This is not a positive mechanism signal,
a control significance claim, or 17 independent historical replications.

Across all 49 full-size datasets (32 positives plus target and 16 controls):

| Verified item | Count |
|---|---:|
| Prefix coefficient decisions | 168,805 |
| Empty-domain rejections | 168,725 |
| Hall rejections | 48 |
| Compatible prefix coefficients | 32 |
| Full extensions / compatible full coefficients | 32 / 32 |
| Prefix / full matching calls | 80 / 32 |

Every exclusion has a finite certificate; no timeout or UNKNOWN is treated as
exclusion. The 3,445-plus-3,445 per-dataset matching-call bounds are respected.
Source intersections may stop at their first exact contradiction, as frozen.

## Recovery gates and ambiguity retained

All gates run before actual/control fitting:

- 64 tiny n=5 fixtures exhaust 99,840 coefficient/q combinations. The 832
  coefficient decisions contain 696 empty domains, 87 Hall failures and 49
  compatible cases, representing 119 complete keys. Feasibility and exact
  supported-position masks agree with direct-source exhaustive enumeration.
  Fixture zero correctly has two compatible linear representatives and eleven
  Hall failures, including every nonzero-quadratic representative.
- All 128 N61 matching-domain fixtures exhaust 124,160 assignments: 92 have
  perfect matchings and 36 have Hall proofs. Exact SCC edge supports agree with
  exhaustive matching unions and the checker's BFS reachability calculation.
- 32 fresh full 1,036-cell positives retain the true normalized coefficient and
  every true key position in both prefix and full support. Every fixture has
  exactly one surviving normalized coefficient in both stages. All 33,152 cells
  replay literally; all true suffix ranks occur in frozen prefix rank sets.
- Identifying the coefficient does **not** identify the key. Constant positive
  zero has no forced key positions. The 31 nonconstant positives have only
  1–13 forced raw-label positions on the prefix and 7–24 after full extension.
  No fixture has a fully identified bijection. These are numeric synthetic
  compatibility/projection gates, not blind meaningful-language recovery.
- Across the 11,136 synthetic suffix cells, 9,457 prefix rank sets are wholly
  legal and 1,679 partly legal; none is wholly illegal, and 739 are singleton
  rank sets. These are pointwise possibilities, not independently chosen ranks
  or a spliceable single plaintext. Full extension does not rewrite them.
- Positive zero retains its 30-label coverage; the other 31 retain 83-label
  coverage. No key/coverage retry, discarded cell or replacement is used.
  Numeric slots are uniform among those excluding at most one previous output,
  explicitly conditioning the synthetic generator on no adjacent doubles.
- All 16 raw-label conjugations of positive 3 transport the exact prefix support
  as required. They are symmetry checks at its true coefficient, not extra
  independent recovery experiments or control fits.
- Nine negative checks reject wrong source coordinates, false empty intersections,
  bad Hall unions, invalid matchings, false SCC supports, missing reflection
  classes, prefix/full exposure confusion, key splicing and a compatibility label
  asserted as a solution. The last is a semantic-label guard, not an automated
  test of historical meaning.

No failure is repaired by changing the frozen model after evaluation. N31's
invalid test, prior recovery failures and N61/N62 UNKNOWNs remain unchanged.

## Independent implementation audit and exposure

`check.py` imports no N63 producer. It independently regenerates fixtures and
controls, checks every coefficient's original-source certificate or complete
matching, and verifies all exact supports by BFS rather than Tarjan SCCs.
It recomputes prefix rank diagnostics separately, verifies that full extensions
are exactly the prefix survivors, checks supplied-key replay, conjugations,
reflection coverage, n=83/cap=30, cell counts, call counts and all source hashes.
It reuses N61's literal matching witness checker, not its matching optimizer.

The completed audit passes. This is separate same-agent code, not independent
human review. It validates certificate soundness, not every internal augmenting
operation or the producer's deterministic choice of first contradiction. Small
oracles enumerate all n=5 keys, not all 83! bijections. The perfect-matching
theorem supplies complete full-size feasibility without that enumeration.

All 1,036 canonical cells are loaded intact from the sole analysis corpus.
The 688 prefix cells constrain coefficient/key recovery. The 348 suffix cells
are only frozen-version-space diagnostics, followed by separately declared
retrospective full-source extension when there is a prefix key. All target data
were exposed previously; no untouched historical holdout or frozen-single-key
prediction is claimed. Positions are zero-based, header-inclusive, half-open.

## Bindings and reproduction

| Artifact | SHA-256 |
|---|---|
| `data/corpus.json` | `6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276` |
| `results/quadratic_clock_preflight.json` | `d61e8c84101d53446d73ced82bc3cfb6f33c6ed40be9442522d8f8721bb29e87` |
| `results/quadratic_clock.json` | `53477c15d0cb6d1ac5e59621e6fa081ad7dbc4f394878be1a82062a2d4e1f668` |
| `results/quadratic_clock_audit.json` | `f2d37936b2b337dd1fa50d35042b77e47403853fce1b235c57a6cd800c0646f1` |

Original result bytes retain the audit-pending producer status; the separate
audit supplies completed verification. Exact protocol/code/primitive/control/
input/coefficient/q/plain/raw and gzip hashes are retained. All bound code and
input hashes still agree. The 49 gzip artifacts total 886,264 bytes. Timed
producer/literal-check/artifact loops take 25.862635 seconds for positives and
13.574098 seconds for actual/controls, not pure optimizer timings. No native
solver, language fit, Internet request or old executable dependency is used.

```text
uv run --no-project python -B experiments/quadratic_clock/run.py --preflight
uv run --no-project python -B experiments/quadratic_clock/run.py
uv run --no-project python -B experiments/quadratic_clock/check.py
uv run --no-project python -B verify.py
```

Writers refuse to overwrite original artifacts. No commit or push is made.

After the reviewed N63 ledger entry and ledger-only manifest update,
`verify.py` passes 14 tests, 24 hash-pinned files and 77 scoped ledger entries.
It verifies baseline integrity, not historical experiment claims or decryption.

## Full solving-objective audit

| Required deliverable | Actual evidence |
|---|---|
| Evidenced complete actual mechanism/key for all nine panels | NOT recovered; one declared family excluded, not a replacement mechanism. |
| Independently meaningful complete plaintext | NOT established; no target rank/letter decoding survives. |
| Independent distinguishing solution validation | NOT achieved; finite proof machinery passes, but target and all controls reject alike. |

The full goal remains active. An exact narrow exclusion is progress, not the
required solution, and baseline verification cannot turn it into one.
