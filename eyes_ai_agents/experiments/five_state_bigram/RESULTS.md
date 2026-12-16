# Direct exit-support propagation: no recovered five-state key

**UNRESOLVED; failed recovery gate.** No actual/control fitting, no target key,
no five-state exclusion and no demonstrated inference improvement.

Keep the exact N786cipher and frozen covered fixtures:5states, exactly37inputs,
common reset0, locally injective output, input-selected state permutations,
universal no-adjacent-repeat, full1036outputs including position0, no word ties
or language. Add only this entailed consequence of observed bigrams:

    Exit[c,t] = OR_s Edge[s,c,t]
    c followed by d => some t with Exit[c,t] AND Available[t,d]

The complete trace must already use such an exit, so this changes propagation,
not cipher semantics or plaintext assumptions. The source keys remain withheld
and no state, chart, key or alignment hint was supplied. No values are fitted
to the actual target in this experiment.

|Case|Status|Seconds|Search starts|Branches|Conflicts|
|---|---|---:|---:|---:|---:|
|source0|UNKNOWN|90.270|1.03|2075956|79756|
|source1|UNKNOWN|90.445|1.13|1939282|75769|

Both used16workers,seed786,90s cap, no hints/restarts. Search began after about
one second; these are not presolve-only failures. Both sources had explicit
known valid physical keys, but inference returned none. Actual/control therefore
remained UNRUN. The budget is shorter than N786's120s, and no comparison of
branch/conflict counts establishes gain or model specificity.

The independent checker enumerates all195five-state partial functions with
universal no-repeat using a different representation, crosses them with all30
proper nonempty next-symbol availability domains, and verifies all5850local
exit-support equivalences. It verifies the added property on every bigram of
the two supplied physical sources, full forward decoding/backward replay and
all universal adjacent input pairs using the pinned independent N786key checker.
It also checks exact input/code/helper hashes, budget/worker/search receipts,
and absence of hints. audit.json PASS; no native UNSAT claim or proof is involved.

The first-symbol/index conventions and source coverage repair are exactly as
declared in N786; this experiment neither redraws nor repairs those sources.
All target data exposed, no untouched split. Sole target data/corpus.json,
all1036cells, coordinates zero-based/header-inclusive/half-open. Known keys,
native models/logs and exact key hashes are retained in source/manifest files.
Current-worktree helpers are small and pinned; old workspace unused.

More time on this unchanged model is not a calibrated recovery strategy. The
next useful inference change would need to handle global availability/state
consistency more effectively and recover known full keys before target fitting.
