# The conditional stutter is a three-cycle; residual-gauge recovery failed

**New deduction from N796: the relative stutter card action must be one
three-cycle, with six fixed cards.** This assumes the common nine-card triple
chart and all four H1/H3/H5/stutter equal-input-word hypotheses. It is not an
established historical cipher property or an independent ciphertext signal.

The fresh residual-symmetry formulation did not pass its recovery gate. No
actual solver was run, no new chart was recovered, and no new exclusion follows
from that failed calibration.

## Exact order-three consequence

N723 leaves a single three-cycle or a single four-cycle for the stutter action.
N796's five independently verified UNSAT cases are exactly the five exhaustive
four-cycle root placements. The four remaining cases0/2/4/7 are exactly the
three-cycle placements. Therefore any surviving geometry has stutter order3.

On the 84 unordered triples, a three-cycle fixes21 positions: its own support
triple and the20 triples of the six fixed cards. The other63 positions form21
three-cycles. Each moving triple and its image share exactly two cards. Direct
enumeration verifies these statements for all four surviving root placements.

The observed transported stutter map contains the path52->27->21, so order3
forces the missing position-map edge **21->52**. These are initial-slot tokens:
0 denotes the initial blank, and c+1 denotes tile c's initial position. They
are not raw ciphertext substitutions, field coordinates, letters or plaintext.
No new output symbol is predicted.

Moving stutter edges and this completion imply pair intersections2. Propagating
those equalities through the four observed partial actions forces11 token pairs
to share two cards; the complete list is retained in audit.json. This is a
necessary layout restriction, not a chart. Known source charts retain every
forced intersection. It is not a statistical claim.

## Residual card-label symmetry

Fixing a stutter representative still permits card renamings that commute with
it and preserve the initial blank triple012. For cases0/2/4/7, these groups have
108/48/120/2160 elements. Complete membership columns distinguish all nine cards
because the chart contains every triple exactly once.

We sort columns lexicographically within each block of fixed cards inside or
outside012. If the three moving cards are entirely inside or outside012, cyclic
rotation allows their smallest-labeled card to receive the least membership
column. These conditions pick exactly one full chart in every residual orbit.
Sorting the fixed blocks and rotating the moving cycle commute and preserve
the blank and fixed stutter. Conjugating every other action carries the same
constraints along. Thus no genuine geometric solution is removed.

Before unknown fits, exhaustive enumeration of all residual renamings on a
complete chart confirms exactly one representative in each case. The independent
auditor also checks all8192 assignments in length4 lex-comparator truth tables,
including every prefix-equality auxiliary assignment, and regenerates both
complete source CNFs. These checks establish formulation correctness, not speed.

## Frozen recovery results

Two fresh geometric fixtures 797000/1 have arbitrary hidden complete charts,
the four actual map-domain sizes27/28/22/14, and stutter's ten fixed tokens plus
3/2/2-vertex paths. Stutter representatives are cases0 and7. They are explicit
geometric benchmarks, not full physical-cipher sources or replacements for the
1036-symbol analysis corpus. Canonically renamed supplied keys satisfy every
base and symmetry clause, independently checked.

| Fixture | Unknown-chart result | Seconds | Conflicts |
|---|---|---:|---:|
| 797000, case0 | UNKNOWN | 20.114 | 264603 |
| 797001, case7 | SAT geometry | 4.424 | 115240 |

Both searches began and performed substantial work; pure presolve time was not
separately measured. Independent native processes, up to16workers, one20-second
call each, no hints/retries. Producer and auditor both exit0. The source1 model
passes every clause and direct chart/card image checks. Source0 remains unknown
to the fitter despite its independently verified supplied satisfying key.

The source recovery gate fails, so **all four actual60-second calls are UNRUN**.
Do not infer infeasibility or that symmetry breaking improves performance.
The source sets differ from N796; solve times are not a controlled speed comparison.
No unchanged longer retry is warranted by this run.

## Evidence and reproduction

Order3 and its consequences follow from the earlier checked proofs, not this
calibration failure. The new audit binds all five old proof hashes and verifies
that they cover every four-cycle case. Prior case coverage of all924 candidate
stutter permutations is independently certified in N796. No plaintext or actual
key is recovered. No blind holdout or target prediction; all data were exposed.

Coordinates: zero-based, header-inclusive, half-open. Sole corpus SHA256:
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Exact input, source-key, program, ancestry and result hashes are recorded in
result.json/audit.json. Audit with:

```
uv.exe run --no-project python -B experiments/triple_h5_centralizer/check.py
```

The frozen producer is run.py with python-sat1.9.dev22; rerunning intentionally
overwrites its artifacts. No old-workspace dependency is used.
