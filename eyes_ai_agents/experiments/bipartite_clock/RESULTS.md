# N67 — global opposite-set condition survives; free clock still UNKNOWN

**No key, plaintext or cipher exclusion.** The canonical prefix has the required
root-pinned K12,13 in its co-column complement, as do all16matched controls and
all32known-clock positives. This exact graph witness is **not** a compatible
wheel/clock key, much less the historical mechanism or meaningful text.

## Registered model and new condition

Same N30/N61model: one arbitrary shared83-label wheel q, arbitrary synchronous
K[t], common time reset, ordinary first symbols and

```text
(q(raw_m[t])+K[t])mod83 in[0:30).
```

No plaintext-identity, language, resource, header omission or new generator.
After translating q(raw0)=0, labels at positions0..11and41..53cannot co-occur
in any source column: every cross distance is at least30. Hence the complement
of the688-prefix-cell co-column graph must contain disjoint12/13sets with
**raw label0** in the12side. This anchor is not a header or time-position index.
`DERIVATION.md`proves the necessity and safe exhaustive search.

This couples two entire sets, rather than N61's independent two-anchor
relaxation matchings. Nevertheless it is still only a necessary condition.
Passing it neither proves all source columns admit phases simultaneously nor
identifies a wheel ordering. No new clock model is selected after evaluation.

## Canonical witness and accounting

```text
A = [0,1,2,3,5,7,17,20,38,45,51,61]
B = [4,15,27,29,30,36,50,63,65,70,71,77,81]
```

These are **raw label sets**, not plaintext, wheel coordinates or letter values.
All156cross pairs are absent from the original prefix co-column graph. The
search returns `SAT_NECESSARY_HOLE` in13entered nodes, with12branches,
17core rounds and1core prune before the witness. The overall clock family
remains UNKNOWN. N61/N62results, N31's invalid test and failed recovery gates
remain unchanged; no missing q/Kis filled from this witness.

All16same N44controls also return a necessary witness, in14–5,144nodes. Across
target and controls there are12,157nodes and zero budget hits. Search effort
depends on raw numeric ordering; it is not an invariant score, p-value or
mechanism signal. No positive inference follows because the target finishes
quickly or because every control survives.

Every dataset gets the same root0, a12/b13, cap30, increasing-Aorder, safe
bipartite-core fixed point and1,000,000-node ceiling. No extra roots, partitions,
pruning rules, starts or timeouts are tried. No actual/control UNSATor UNKNOWN
occurs. If a required branch had exceeded the budget it would remain UNKNOWN,
not an exclusion.

## Proof gates, controls and recovery limits

-128tiny graphs exhaust3,715disjoint pinnedA/Bsubset pairs, including231valid
  holes. Results agree exactly:57SATand71UNSAT. Returned witnesses and all
  deterministic bitset versus literal-set search transcripts/counters agree.
-64small known-clock fixtures (32each n7/L2andn9/L3) pass full physical replay,
  supplied translated-qholes and returned search witnesses. They total2,624
  cells; their64searches use128nodes. They are not a truncated Noita corpus.
-32fresh full1,036-cell known-clock positives all pass before target testing:
  all33,152cells replay, every supplied geometric hole and returned hole is
  valid, and searches finish in12–294nodes,761total. This calibrates finding
  the necessary groups, **not ciphertext-only historical-qor language recovery**.
-Positive2has82prefix raw labels; the other31have83. It is kept unchanged,
  with every83wheel variable retained, not resampled or silently reduced.
  Synthetic numeric plaintext slots explicitly exclude at mostone previous raw
  output. No adjacent-double property is asserted for every arbitrary phase key.
-16global renamings of positive0transport the geometry after reanchoring raw0.
  They check all full cells/supplied holes, not extra searches, independent source
  replications or actual-key recoveries.
-0/1/7/8-node fixtures distinguish UNKNOWNbefore an unexplored required state
  from a complete proof exactly at the cap. The nonempty fixture needs3nodes
  for SAT; the empty graph is UNSATin1node when permitted, UNKNOWNat0.
-Eight negatives reject overlapping groups, missing root, a false cross edge,
  lost Aordering, wrong dimensions/budget, UNKNOWNpromoted to UNSATand an
  invented original-column graph edge.

The16N44controls retain named panel/split histograms, within-panel equality
patterns, no doubles and all534fixed context cells. No resampling. Their fixed
construction uses previously exposed full-data information, including suffix
counts; this is not a new untouched historical holdout or significance test.

## Independent audit and bindings

`check.py`imports no N67producer. It reconstructs every graph edge from original
panel/position values; uses literal sets rather than bit masks; replays every
entered/pruned/branched state, exact bound, counter, stop and transcript hash;
regenerates all fixtures/keys/controls; validates every supplied/returned hole
against both H and original columns; and binds n83/L30/a12/b13/root0/budget.
All49full datasets pass the independent source/search audit.

This supplies a complete finite independent search replay, not a native solver
status. A digest alone would not certify UNSAT; reproduction from the pinned
inputs is essential. No actual exclusion is asserted here. Same-agent independent
code is not independent human review, full q/Kconstruction or semantic validation.

- Preflight: `34cb69560537143fbbbcd82fd09c7c76563aaea713841818414bd462272d6f6b`.
- Original result: `63c1fab711361f3dd5d2b1fda8af1098ece721a748235b85c7806c0786b25284`.
- Completed audit: `7fb5d3f4cb2d01592243097388594bcfa07c92678af8a6c56b6cbe2220382c2c`.

Exact input/code/protocol/primitive/control/q/K/plain/raw/artifact hashes are
retained. Original producer status remains audit-pending; the separate completed
audit supplies verification. No execution failure, native solver, source
acquisition, language fit or complete cipher-key fit occurred. All49gzip
artifacts total115,141bytes. Timed producer/literal-check/artifact loops total
0.358892seconds for positives and0.398672for target/controls, not kernel timings.

```text
uv run --no-project python -B experiments/bipartite_clock/run.py --preflight
uv run --no-project python -B experiments/bipartite_clock/run.py
uv run --no-project python -B experiments/bipartite_clock/check.py
uv run --no-project python -B verify.py
```

Writers refuse overwrite. Sole full analysis corpus `data/corpus.json` remains
1,036cells, SHA256
`6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276`.
All positions zero-based/header-inclusive/half-open. Only688prefix cells build
the new constraints;348suffix cells are unused by this test. All target data
were previously exposed. No plaintext prediction or genuinely unseen holdout
is claimed. No commit or push is made.

After the reviewed ledger-only manifest update, baseline verification passes
14tests,24hash-pinned files and81scoped ledger entries, not a decryption.

## Full solving-objective audit

Actual complete mechanism/key: **not recovered**. Meaningful all-nine plaintext:
**not established**. Independent distinguishing solution validation: **not
achieved**. This global necessary condition survives on both target and controls.
It cannot substitute for any of those deliverables. The complete goal stays
active, with no overall research blocker or broad clock/cipher exclusion.
