# N45 — verified exact exclusion of the frozen cap-26 reserve-cycle model

**Every initial top is refuted on the688cell prefixes.** Nine hypotheses need
forbidden selector0at a first cell; the other74have independently checked
UNSATcertificates on their eight-token necessary subsets. This exactly excludes
the SPECIFIEDmodel below, not an arbitrary deck cipher or Noita's language.

No historical key, plaintext or language is recovered. N44's original finite
search remains non-excluding; N45supplies a NEWexact constraint result rather
than relabeling that unsuccessful optimizer as a proof.

## Exact scope and necessary condition

One shared unknown83card initial deck/top; select a nonzero rank1..82, swap it
with top, emit, advance all82reserve slots forward1while fixing top. Globally
at most26active selector ranks, arbitrary positions, ordinary first symbols.
No extra update, panel-specific key, plaintext alignment or header exception.
Larger/homophonic selector alphabets, other reserve-cycle structures/strides,
different operations and broader deck families are NOTexcluded by this result.

For each fixed H, ciphertext determines token ownership independently of q.
If token bhas initial reserve position q_b, its selected residue at time t is
`q_b+t mod82`. Let O_bbe the SETof training time residues for that token. Every
full key must therefore satisfy `q_b+O_b subset U`, |U|<=26, with all q_bdistinct.
No language or supplied equal-plaintext hypothesis is involved.

Sort tokens by decreasing distinct-residue count, decreasing occurrence count,
then label; freeze the first8. The first token's q=0is a valid common cyclic
gauge. If no injective placement of those eight patterns has union size<=26,
no complete82token key can exist for that H. A surviving subset would be only
UNKNOWNfor the full model; no arbitrary completion is inferred.

All74eligible tops are UNSAT, so no surviving necessary subset or unresolved
budget branch remains. Together with the9coordinate-based first-selector
rejections, these cover every possible initial top0..82. No q or target key
is returned; its value/hash are null, not an empty or historical key.

## Input, evaluation and complete work

All1,036canonical symbols are loaded unchanged from the sole analysis corpus
`data/corpus.json`, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
Coordinates zero-based/header-inclusive/half-open. Only each firstfloor(2*n/3)
cells,688total, enter constraints, including every first symbol/reset. Suffix
values are loaded for full-input integrity only; no suffix calculation occurs.
The full target and N44failure were exposed; this is retrospective exact
deduction, not a blind forecast or independent new ciphertext.

Depth-first search uses fixed row/position order, cyclic bitset unions,
injectivity/union-cardinality pruning and ONLYfully failed-state memoization.
The500,000position-test cap is checked BEFOREroot/every attempted position,
including already-used/pruned choices. Interrupted parents are never cached as
failed. No temperature, score, extra seed or post-evaluation subset expansion.

| Exact target work | Count |
|---|---:|
| Initial tops covered | 83 |
| Direct selector0rejections | 9 |
| Complete eight-token UNSATproofs | 74 |
| Total position tests | 598,920 |
| Per-top tests, minimum–maximum | 4,839–8,611 |
| Fully failed memo states across eligible tops | 7,303 |
| Budget UNKNOWNs / SATsubset survivors | 0 /0 |

Each entry retains its exact selected patterns and ALLsupporting source token
occurrences, input-pattern digest, counters, failed-state graph digest and
ordered transcript digest. The independent checker reconstructs them from raw
coordinates; there is no fabricated plaintext or fitted N44q input.

## Preflight and controls

All preregistered checks pass BEFOREtarget constraints are searched:

-64degree5cases ×5tops, checked against complete4!reserve-order oracles with
  anchor gauge and cap2:38SATsubsets,147UNSATsubsets and135direct top-zero
  rejections. No tiny UNKNOWNor oracle disagreement occurs.
-16fresh domain-separated, prior-key-checked degree83uniform26selector plants
  mechanically satisfy the FULLtoken law. Every raw corpus covers83labels and
  every frozen true-top8token subset is found SATwithout receiving q. Search
  requires2,146–42,957tests, within the same500,000cap. This is subset-witness
  calibration, NOTunknown full-deck or character recovery.
- Explicit0/1/7test budgets retain UNKNOWNwithout overshoot; a witness finishes
  at exactly8tests. A one-row contradiction finishes at exactly1test. Corrupt
  duplicate-position, wrong-union and truly over-cap witnesses are rejected.
-16global renamings transport the already selected subset/row order and H;
  time-residue constraints and feasibility remain unchanged. This is not a
  default label-tie-sensitive subset-selection equivariance claim or a null.

The exact16N44raw controls are reused byte-for-byte, verified by hashes. They
retain all pinned contexts, literal copies/motif values, per-panel/split labeled
histograms, within-panel equality/overlap structure and absence of doubles.
Identical selection/search/admission/cap budgets apply to every control.

All16controls are also completely excluded under this same narrow family.
Across target+controls there are1,262UNSATsubset proofs,149top-zero rejections
and10,379,264position tests, below the705,500,000maximum. The largest individual
top proof uses19,435tests. There are126,561failed states in total; no full-data
budget UNKNOWNor necessary-subset survivor. These are dependent alternatives/
overlapping constraints, not statistical replications or discovery p-values.
Control refutation frequency does not favor a different historical mechanism.

## Independent complete proof verification

The checker imports no producer/fitter. It derives tokens by inverse ownership,
uses explicit frozenset shifts/unions rather than producer bit rotations,
regenerates positives using position tables, and independently reconstructs the
raw control context mask. Every SATpreflight witness is checked directly.

For EVERYactual result, an independent ascending traversal verifies the exact
counters, witness/status, failed-state hash and ordered transcript. EACHclaimed
UNSATis additionally enumerated in REVERSEposition order using a separate
failed-state cache. Both complete traversals agree on the failed-state graph
and work counts. Every top/model exclusion and all16control screens pass.
These are verifications of the same constraints, not extra selected fits.

No timeout, retry, node-budget defect, parameter change or code repair occurs.
All implementation dependencies are standard-library/current-workspace checks;
the old workspace is not an executable dependency. Original N44/N42results and
their audits remain hash-bound and unchanged.

## Reproduce and bindings

```text
uv run --no-project python -B experiments/token_union/test_engine.py
uv run --no-project python -B experiments/token_union/run.py
uv run --no-project python -B experiments/token_union/check.py
uv run --no-project python -B verify.py
```

Original output writers refuse overwriting. The separate independent audit
does not rewrite the producer's pending-audit string.

- Preflight SHA256: `f767c61cbd9aa2eb4e7bba7ed32ec7da76f6981538e374489b64c25c75b9fce0`.
- Result SHA256: `f74145dcdead24ba3d52a59c253f0a0975ab375ed857cce9318923eec40c08c8`.
- Audit SHA256: `2dacbea68fd4cbfa52466d9f79423842942aa765fb335c72852328bad631574f`.
- Every input/code/protocol/context/control/prior-report hash is bound in the
  result; per-top pattern hashes bind the derived constraint inputs.

After the reviewed N45ledger addition and ledger-only manifest update,
`verify.py` passes14tests/24pinned files/59scoped entries. This checks baseline
consistency, not recovery of Noita's plaintext or unreviewed old conclusions.

## Full objective audit

| Required deliverable | Evidence/status |
|---|---|
| Historical mechanism/key decoding all nine panels | This precise candidate family is refuted; no actual key. NOT ACHIEVED. |
| Independently meaningful complete plaintext | No Noita characters fitted. NOT ACHIEVED. |
| Independent solution replay/distinguishing prediction | Exact negative-model proof only. NOT ACHIEVED. |

The full solving goal remains active and unsolved. This removes one concrete
small-selector mechanical interpretation without plaintext alignments, not
the need to recover and independently support the actual construction/meaning.
