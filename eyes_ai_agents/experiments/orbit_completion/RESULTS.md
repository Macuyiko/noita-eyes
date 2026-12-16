# N47 — verified exclusion of the frozen fixed-reserve-stride family

**Every stride-2 top is independently refuted by the separately registered
subset-plus-capacity test. Combined with unchanged N46/N45 proofs, all 82 fixed
reserve strides are excluded under the exact cap-26 shared-reset model below.**
The complete independent audit passes; no broader deck exclusion is claimed.

No historical key, language or plaintext is recovered. Original N46 partial-SAT
answers and its UNKNOWN outcome remain unchanged. N47 adds a new necessary
condition; it does not overwrite or retrospectively repair N46.

## Exact model and genuinely additional constraint

Same shared unknown 83-card reset, nonzero selector ranks, swap with top, emit,
rotate the 82 reserve positions by stride 2, global selector cap 26, ordinary
first cells. Other fixed strides are covered only by source-bound N46/N45
proofs. No supplied plaintext equalities, special header, extra update or
panel-specific dictionary.

The SAME eight richest clock-2 token rows and anchor q=0 are selected as N46.
Every target/control selected row and all-pattern digest agrees with that
original report. The new condition uses only the richnesses of ALL 82 tokens
to test whether the partial placement can have enough selector capacity and
reserve slots in each of its two 41-position orbits.

A full q permutation assigns exactly 41 tokens to each parity. If a partial
assignment uses e/o slots with E/O required selector positions, some capacities
a,b must satisfy a+b<=26, E<=a, O<=b. A remaining token with richness r needs
r selectors in its assigned parity. Therefore every remaining r must be at
most max(a,b); count(r>b)<=41-e and count(r>a)<=41-o. Empty patterns remain
zero-richness tokens occupying slots. These conditions exactly characterize
PARITY-only completion, not full geometric pattern compatibility.

Prune only when no capacity pair works. Producer enumerates literal counts and
fixed increasing capacity pairs. The independent checker uses an order-statistic
threshold reduction, tested against exhaustive reverse capacity-pair AND token-
parity assignments. Search remains increasing-row/position DFS with the original
eight rows, fully failed-state cache and hard 500,000 position tests per H.
Root and every attempted position are charged before execution; interrupted
states cannot become exclusions.

## Preflight before any Noita search

All preregistered gates pass:

- Source-bound N46/N45 full result/proof replay: 69,822,483 N46 and 10,379,264
  N45 position tests independently verified. Original reports remain unchanged.
- 128 capacity fixtures: 46 feasible, 82 infeasible. Literal producer, independent
  order-statistic checker and exhaustive parity assignment results agree.
- 64 degree-5 cases, all five tops, all four token rows, complete physical 4!
  reserve-order oracles: 40 SAT, 146 UNSAT and 134 direct top-zero rejections.
  No tiny UNKNOWN or disagreement.
- 16 fresh domain-separated stride-2 plants, full supplied-key token laws and
  all true partial capacity states checked. All raw corpora cover 83 labels;
  no new key matches N41/N42/N44/N45/N46 or one another. All true-H eight-row
  subset-capacity searches find SAT without receiving truth, in 149–42,023
  tests, 161,228 total. This is necessary-subset calibration, not complete key
  or character recovery.
- Unchanged N45 hard 0/1/7/8 budget and corrupt-witness fixtures; new tiny screens
  at limits 0/1/7/8; five new wrong-mask/duplicate-q/no-capacity-split/wrong-
  remaining-token/wrong-occupancy negatives; 16 all-row transported renamings.
- All 16 unchanged N44 raw controls regenerate with exact source/context/
  labeled split histogram/copy/equality/no-double bindings.

The prior full proofs are replayed again before the target run. Positive truth
is never supplied to the subset search, and no key/seed/subset/cap/budget is
changed after seeing outcomes. No failed gate is hidden or retied.

## Verified Noita result and complete new work

All 1,036 canonical cells come solely from unchanged `data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates are zero-based/header-inclusive/half-open. Only each first
floor(2*n/3) prefix, 688 total cells, enters constraints; suffixes are loaded
only for source/control integrity. Every target value and N46's diagnostic
partial witnesses were already exposed. This is retrospective exact deduction,
not a blind forecast or independent observation.

| New Noita work | Count |
|---|---:|
| Possible initial tops covered | 83 |
| Direct forbidden-selector-zero rejections | 9 |
| Complete subset-plus-capacity UNSAT results | 74 |
| SAT survivors / budget UNKNOWNs | 0 / 0 |
| Position tests | 381,702 |
| Eligible-top test range | 4,019–5,987 |
| Capacity predicate search calls | 54,794 |
| Capacity pairs tested | 20,381,599 |
| Capacity prunes | 50,140 |
| Fully failed memo states | 4,654 |

The result covers every top; its source coordinates, selected rows, full
richness vector, counter/transcript/failed-state hashes and exact scope are
retained. A full q/key and its hash remain null. There is no language fit or
Noita character output.

## Controls, budgets and dependence

Identical complete policy and budgets apply to the same 16 N44 controls. Each
producer screen also refutes every possible top. Control position-test totals,
in original control order, are:

```text
274856,386870,403843,426065,379734,396790,335290,318562,
335536,315528,346606,278464,386048,428606,377028,315200
```

Across target plus controls: 1,262 subset-capacity UNSAT results, 149 direct
top-zero rejections, 6,086,728 position tests. Individual top work ranges from
83 to 13,777, below the frozen 500,000 cap; no budget UNKNOWN or SAT survivor.
Search makes 763,507 capacity calls, tests 283,234,868 capacity pairs and prunes
689,294 times on capacity. There are 74,213 fully failed memo states. Reused
proofs and independent replays are verification work, not additional selected
target fits or an enlarged fitting budget. SAT witness serialization and direct
audit checks are outside search counters, as explained in DERIVATION.md.

Related top hypotheses, overlapping rows and these controls are not independent
replications or discovery p-values. Their refutation frequency does not identify
a historical alternative. The same structure-preserving controls receive the
same selection and search opportunity, without replacements.

## Complete independent audit and exact combined scope

The full standalone checker passes. It reconstructs inverse clock-2 token rows,
literal full richness and all source bindings; independently reproduces every
ascending frozenset transcript/counter and order-statistic capacity decision;
and re-enumerates EACH UNSAT in reverse position order with its own cache.
It also replays every N46/N45 dependency and checks unchanged selected rows.

The verified class-2 result plus unchanged class-0/1/41 proofs excludes
all 82 FIXED reserve strides under shared 83-card reset, at most 26 globally
fixed nonzero selectors, swap-top then reserve update, ordinary first cells.
Ordinary position conjugacy also covers the corresponding uniform reserve
cycle types. Unequal reserve-cycle lengths, moving output positions, larger
alphabets, special headers, extra operations and broader deck families remain
outside that exclusion. This does not reinterpret N46's original partial-SAT
test or its reported UNKNOWN outcome.

## Reproduce and bindings

```text
uv run --no-project python -B experiments/orbit_completion/test_engine.py
uv run --no-project python -B experiments/orbit_completion/run.py
uv run --no-project python -B experiments/orbit_completion/check.py
uv run --no-project python -B verify.py
```

Original output writers refuse overwriting. Every source/code/protocol/control/
prior-proof hash is bound in the report. The separate audit does not rewrite
the producer's pending-audit string.

- Preflight SHA256: `2a663cde608d8c9dff3dbba3a71df2d8937b8e8f7b1f8b23b350dc567f59fa20`.
- Result SHA256: `80f4d08049762dbf25054439ef679d64868819b335dec43dca667cc2584e1f26`.
- Independent audit SHA256: `04987dea2e2aded3f5c7a5acd8a4c99d1aae5b6cb8ad82e0d1a7887ac437b560`.

After the reviewed N47 ledger addition and ledger-only manifest update,
`verify.py` passes 14 tests/24 pinned files/61 scoped entries. This checks
baseline consistency, not recovery of Noita plaintext or historical meaning.

Historical mechanism/key, independently meaningful complete nine-panel text
and distinguishing solution validation remain NOT ACHIEVED. The full solving
goal stays active; a narrow negative model proof cannot close it.
