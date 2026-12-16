# N691: shared reversal matching is feasible, not identified

The actual necessary reversal model is feasible in0.153seconds total,
0.121native seconds with16workers. CP-SAT reached search at0.08seconds,
reporting2683branches and1conflict. Its selected22 relation classes contain
32disjoint partner pairs, covering64 of68 labels and leaving4 external partners.
No nine-card endpoints, complete cipher key or plaintext were recovered.

## Identity coupling

In the arbitrary ordered-pair action of N690, reversal R:(a,b)->(b,a) is a
fixed-point-free involution commuting with every relative card permutation.
The connected68-label component lies within the72 distinct pairs, so at most
four of its labels can have reversed partners outside the component.

For two known edges x->y and u->v of a relative map T, commutation implies
`R(x)=u` iff `R(y)=v`. Unioning these equal Boolean pair variables gives
1197 classes:1150 can individually be matchings,47 cannot because they contain
overlapping edges. Select classes with disjoint endpoints covering at least64
labels. This couples the four maps without guessing a numeric symbol chart.
The actual graph has no vertex forced unmatched by these classes alone.

This is a necessary relaxation. It does not impose common nine-card endpoints,
complete the hidden labels' actions, or prove the chosen matching is the true
reversal. A subsequent endpoint search must retain alternative matchings;
freezing this arbitrary witness would discard untested possibilities.

## Assumptions and input

Same four corrected trimmed equal-input hypotheses as N690:
E2[40:71)~E2[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50).
Coordinates are raw zero-based/header-inclusive/half-open. Sole actual corpus
data/corpus.json remains1036 symbols; only the connected component is used
for this necessary action test. Equal input words remain hypotheses. No
plaintext alphabet, language, numeric encoding or pivot recipe is assumed.
All actual data were previously exposed; no unseen prediction is claimed.

## Controls, audit and receipts

All16 fresh nine-card controls pass with the same16workers/seed691/no-hints
configuration,10seconds allowed each. The actual budget was30seconds after
all controls passed. Actual and controls together took2.266seconds. Controls
return32 or33 matched pairs, without requiring the planted reversal itself.
Every planted reversal remains compatible with all inferred equalities.

The negative68-point map with a single5-cycle and63fixed labels forces all
five cycle labels unmatched; four outside partners cannot accommodate them.
This exclusion has an independently checked class-incidence certificate,
without relying on a native INFEASIBLE status. Tiny64 two-map fixtures were
checked against all15 six-label perfect matchings,960 decisions total.

Independent standard-library audit constructs relation classes by graph
traversal rather than union-find, checks all valid/invalid classes, every
source truth involution and class equality, all selected matching edges and
commutation implications, raw target maps, negative forced-unmatched bound,
16-worker logs and exact hashes. Audit PASS. Feasibility proves this
relaxation's compatibility only, not endpoint compatibility or the mechanism.

Result SHA-256: `e29842d6ccea9a16b76bc9d02b5bce954df214b5060372cc3a8065d80fa9f2a7`.
Auditor SHA-256: `e25633a404ccf953c2576b0aee056021fe13cb90f0f10c032b0616862fe72538`.
Input, corpus, plan, producer and source hashes are in result.json; native
log hashes and counters accompany every fit. Run command:
`uv run --no-project --with ortools==9.15.6755 python -B experiments/ordered_reversal/run.py`;
then audit.py with standard-library Python -B.

The structural reduction is concrete: unknown reversed pairs would collapse
the72 ordered labels to36 unordered edges on9 cards. Identifying a common
endpoint chart, jointly with reversal rather than freezing a fitted matching,
is the remaining inference problem. The puzzle is still unsolved.
