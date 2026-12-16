# N385. Four exceptional reads under the full legacy equality list

Across 98 maximal shared-input runs, one has conflicting output pairs.
It aligns E4[51:98) with E5[52:99). The six conflict edges are covered by
at least four aligned positions. Four disjoint edges give a lower bound
of four, and the minimum covers are

* {56, 58, 66, 67}
* {56, 58, 67, 93}
* {56, 66, 67, 91}
* {56, 67, 91, 93}

These are E4 raw indices. Both 56 and 67 occur in every minimum cover.
E5 positions are one larger. The bound applies to any state-dependent readout
with shared fixed updates and distinct cards, provided the full policy holds.
It is tight for the local partial-bijection relaxation. Four read occurrences
can involve fewer than four distinct symbols. The existence of a two-slot
switch, a fixed gate and a global key remains open.

Both P4 variants have 99 runs and zero conflicts in this test. The switch
therefore needs at least four differing read choices to retain the full
policy on this run. A seam-policy repair removes the local obstruction
with a single relaxed equality. The two counts measure different changes.

All 1036 corpus cells are retained. Raw zero is external under the model.
An independent enumeration from policy pair offsets checks all runs and
minimum covers. Weighted bipartite matching confirms the minimum count.
The label-renaming check preserves the result. The initial planted deck
pair did not generate a conflicting run. It was replaced before examining
target runs with explicit decks [0,1,2,3] and [0,2,1,3]. The new fixture
checks the bound, reversible decoding and no consecutive doubles.
All target data was previously exposed.
