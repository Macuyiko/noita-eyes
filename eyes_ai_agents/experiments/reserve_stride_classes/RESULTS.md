# N46 — three stride classes excluded; class 2 remains UNKNOWN

**Exactly 42 of 82 fixed reserve strides are excluded under the frozen cap-26
shared-reset model. The other 40, the gcd(stride,82)=2 class, remain UNKNOWN.**
The complete independent audit passes. No full-family exclusion, historical key,
plaintext, language or solution is claimed.

## Frozen model and complete class reduction

One common unknown 83-card reset for all nine panels. At each cell choose a
nonzero rank 1..82, swap that card with top, emit it, then rotate all 82 reserve
positions by one constant stride s in 0..81, fixing top. Globally at most 26
active selector ranks; every first cell is ordinary. No supplied equal-plaintext
alignments, special headers, extra update or panel-specific dictionary.

Reindex reserve coordinates by a unit u modulo 82 while transforming the common
initial deck and selectors. This preserves every output and selector count and
sends stride s to us. All 82 strides fall into four unit orbits; explicit unit
witnesses and every base-position/top-swap conjugation are checked independently.

| Representative | Class size | Result for Noita | Evidence |
|---:|---:|---|---|
| 0 | 1 | EXCLUDED | Prefix contains 83 distinct labels; orbit bound is 27. |
| 1 | 40 | EXCLUDED | Unchanged N45 source-bound proofs independently replayed. |
| 2 | 40 | UNKNOWN | All 74 eligible tops admit the frozen eight-row subset. |
| 41 | 1 | EXCLUDED | Prefix contains 83 distinct labels; orbit bound is 53. |

These exclusions extend by ordinary position conjugacy to reserve permutations
with the corresponding uniform cycle types: identity, a single 82-cycle, and
41 two-cycles. The two-41-cycle type remains UNKNOWN. Unequal reserve-cycle
lengths, a moving output point, larger selector alphabets and broader deck
families are NOT excluded.

## Exact orbit-coverage and reused class-1 certificates

If the reserve rotation has orbit length L and there are at most 26 active
positions, only the initial top and the initial reserve cards lying in those
positions' orbits can ever reach top. Thus V<=1+26L across panels with a shared
reset/dictionary. For L=1 and L=2 the report retains the first 28 and 54 distinct
prefix-label coordinates, respectively. Each exceeds its exact bound. No top
identification or language premise enters either certificate.

Class 1 uses the original N45 result unchanged: nine first-selector-zero
rejections and 74 eight-token UNSAT proofs. Its preflight and all 17 original
target/control proofs are independently replayed before the new screen, and
again in the complete N46 audit. This is dependency verification, not additional
chosen fits or a rewritten N45 search.

## New class-2 necessary-subset search

For a proposed initial top H the raw sequence determines token ownership. The
selector residue of initial token b at time t is q_b+2t mod82. ALL 82 occurrence
sets O_b={2t mod82} are regenerated BEFORE ranking by distinct residues, count
and token label. Multiplication by 2 collapses time residues; transforming only
N45's already-selected eight rows would be the wrong selection policy.

Freeze the richest eight rows, anchor the first q=0, require distinct positions
and a common translated union of size at most 26. The unchanged N45 exact DFS
and fully failed-state cache are reused. Root and EVERY attempted position count
against the same hard 500,000-test budget, checked before execution.

| New Noita class-2 work | Count |
|---|---:|
| Tops covered | 83 |
| Direct first-selector-zero rejections | 9 |
| SAT necessary subsets | 74 |
| UNSAT subsets / budget UNKNOWNs | 0 / 0 |
| Position tests | 1,795,522 |
| Eligible-top test range | 5,248–112,524 |

Every returned subset union has 26 positions. Every subset is a necessary-test
compatibility witness ONLY: the remaining 74 token patterns are not constrained
geometrically. No q completion, full-model compatibility, full key or plaintext
is inferred. The model is UNKNOWN despite the lack of timeouts.

Post-evaluation inspection of the stored witnesses finds that all 74 put those
26 selectors in the even reserve orbit and none in the odd orbit. Those
PARTICULAR witnesses cannot extend to a key covering all 83 observed labels.
Other subset placements may exist. This diagnostic does NOT change N46's search
or turn its SAT results into UNSAT; a separately frozen additional necessary
completion constraint is required for that new question.

## Corpus, controls and full accounting

All 1,036 canonical cells come solely from unchanged `data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based/header-inclusive/half-open. Only the first
floor(2*n/3) cells per panel, 688 total, enter orbit/pattern constraints. Suffix
values are loaded only for source/control integrity, not a new constraint or
language fit. Target and earlier model failures were already exposed: this is
retrospective deduction, not a blind prediction or independent new observation.

The identical complete four-class policy applies to all 16 unchanged N44 raw
controls. All original seeds/hashes, contexts, labeled split histograms, copies,
within-panel equality and absence-of-doubles are independently checked. Each
control likewise excludes classes 0/1/41 and retains UNKNOWN class 2.

| Control | New class-2 tests | SAT subsets | UNSAT subsets | Direct rejections |
|---:|---:|---:|---:|---:|
| 0 | 893,574 | 72 | 2 | 9 |
| 1 | 5,976,586 | 76 | 0 | 7 |
| 2 | 7,121,607 | 58 | 17 | 8 |
| 3 | 3,731,086 | 75 | 0 | 8 |
| 4 | 3,984,954 | 74 | 0 | 9 |
| 5 | 1,139,698 | 74 | 0 | 9 |
| 6 | 4,729,505 | 71 | 3 | 9 |
| 7 | 3,268,184 | 74 | 0 | 9 |
| 8 | 11,189,166 | 10 | 64 | 9 |
| 9 | 3,425,244 | 74 | 0 | 9 |
| 10 | 964,672 | 74 | 0 | 9 |
| 11 | 3,515,907 | 69 | 5 | 9 |
| 12 | 5,471,451 | 73 | 1 | 9 |
| 13 | 2,007,206 | 74 | 0 | 9 |
| 14 | 5,407,066 | 72 | 2 | 9 |
| 15 | 5,201,055 | 73 | 1 | 9 |

Across all 17 new screens: 69,822,483 position tests, 1,167 SAT subsets, 95 UNSAT
subsets and 149 direct top-zero rejections. No budget UNKNOWN; maximum individual
top work is 445,354 tests. All work is below the frozen maximum 705,500,000 tests.
The reused class-1 proof contains 10,379,264 old tests, reported separately from
new search. Dependent top/window constraints and control refutation rates are
not independent replications, discovery p-values or a historical model signal.

## Preflight and independent audit

All frozen checks pass before target search:

- All 82 stride-to-class unit witnesses and exhaustive 83-position base and
  82-top-swap conjugations; 64 tiny known-key cases with every reserve unit.
- 64 full orbit plants with strides cycling 0/1/2/41, without demanding impossible
  full coverage from low-order models; exact 27/28 and 53/54 boundary fixtures.
- 64 degree-5 cases, all five tops, complete physical 4! reserve-order oracles
  and all four token rows. No tiny UNKNOWN or disagreement.
- 16 fresh domain-separated degree-83 stride-2 plants; all full supplied-key
  token laws and actual coverage match. All new key hashes differ from prior
  N41/N42/N44/N45 and one another. Every true-top eight-row subset is SAT without
  receiving truth, using 121–7,218 tests. This is necessary-subset calibration,
  not unknown full-key/character recovery.
- Unchanged N45 0/1/7/8 hard-budget and corrupt-witness fixtures, new wrapper
  forwarding, and 16 transported-subset renaming checks. No resampling or repair.

The independent checker imports no new producer/fitter. It derives inverse
token ownership, incremental clock-2 residues, explicit orbit coverage and
position-table mechanics; reconstructs every selected/all-pattern digest and
source occurrence; and verifies all SAT witnesses directly. Every search gets
an independent ascending frozenset traversal matching its full transcript and
counters. Every claimed UNSAT also gets reverse-order enumeration and failed-
state verification. Full source-bound N45 dependency replay passes twice as
described above. No producer outcome is overwritten by the audit.

## Reproduce, hashes and full objective boundary

```text
uv run --no-project python -B experiments/reserve_stride_classes/test_engine.py
uv run --no-project python -B experiments/reserve_stride_classes/run.py
uv run --no-project python -B experiments/reserve_stride_classes/check.py
uv run --no-project python -B verify.py
```

Original writers refuse overwriting. All code/input/control/protocol/prior-proof
hashes are bound in the report. The target key and target-key hash are null.

- Preflight SHA256: `a636c41af33f6ac47a14f232aeb7049a8d14db1b4b3c166d9528815b448f0b89`.
- Result SHA256: `586ad5145559cf83d94c71124d4181327d63b3ad51dc7f67a8a85b0ffaaa9749`.
- Independent audit SHA256: `db1db0fd587adfc4ffa242056ba454eaeddef6fe1910d144caab96d4a4b2df5d`.

After the reviewed N46 ledger addition and ledger-only manifest update,
`verify.py` passes 14 tests/24 pinned files/60 scoped entries. This verifies
baseline consistency, not plaintext recovery or unreviewed historical claims.

Historical mechanism/key, independently meaningful complete nine-panel text
and distinguishing solution validation remain NOT ACHIEVED. The full goal is
active. N47's separate protocol concerns two-orbit completion capacity; it
does not revise N46's UNKNOWN outcome or authorize an uncalibrated target fit.
