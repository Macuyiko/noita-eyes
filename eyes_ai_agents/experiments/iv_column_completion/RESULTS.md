# N202: fixed-table completion is exact; selected flow tables do not recover keys

The missing-edge check is now exact for a FIXED membership table. It gives no
useful key recovery on the tested flow witnesses: all24 compatible cases already
supplied81 or all82 true permutation edges. No chosen table with80 or fewer
supplied edges completes. These facts concern one frozen disaggregation per
existing flow, not every feasible table. The Eyes remain unsolved; no actual
Eyes fit, mechanism, key, plaintext or language is established.

## Exact completion criterion

For a missing tail x form the signature (M[1,x],...,M[T-1,x]); for a missing
head y use (M[0,y],...,M[T-2,y]). Edge x->y is permitted exactly when the two
signatures agree. The residual graph splits into complete bipartite signature
groups. Equal tail/head counts in every group are necessary and sufficient for
a completing permutation, provided the already assigned edges respect M.

Unequal counts give an explicit Hall shortage for this M. Equal counts allow
pairing within each group; with A=M[0], induction on the recurrence establishes
M[t,x]=1[G^t(x)in A] throughout the prefix. This is a mechanical witness, not
historical key identification or character interpretation.

## Frozen diagnostic of N201 witnesses

Every existing3330 feasible flow case is disaggregated ONCE. Forced diagonals
are retained; optional closed residues are0. For each interval, optional path
diagonals are chosen in ascending (source reveal-order rank of path head,
diagonal index). Missing-edge pairs use the same reveal-order ranking. No
alternative table, fit, restart or suffix-guided selection is tried.

| Outcome | Cases | Scope |
|---|---:|---|
| Fixed-table Hall shortage | 3306 | Excludes only the chosen table |
| Complete permutation | 24 | 16 with81 supplied edges;8 with82 supplied |
| Earlier infeasible flow cases skipped | 30 | 24direct row failures+6cuts, fully accounted |

The24 completions consist of three cases for each original/global source view:
two depth80 cases add one supplied edge, leaving only one missing edge, plus
the depth82 full-key case. All equal the supplied normalized G and admit348/348
suffix symbols with their frozen A. Since bijectivity already fixes the sole
missing edge, these are essentially supplied-key checks, not blind recovery.
No shuffled-control chosen table completes. Nested cases and globals are
dependent; no statistical significance or full-family exclusion follows.

## Explicit warning against an unsound future cut

For source200001 with ZERO assigned edges, the chosen flow table has a Hall
shortage. Yet the supplied source G/A yields a DIFFERENT table for the SAME
observations and empty partial permutation, with all rows of size30 and exact
679body-prefix/348suffix replay. counterexample.json binds both table hashes
and the supplied key hash. Therefore rejecting this fixed table cannot justify
rejecting its partial G or all flows/disaggregations. A future inference method
must allow its optional membership choices to change.

## Independent verification

933384 tiny cases exhaust reserve sizes1..4, T1..3, ALL binary tables and ALL
partial injections. Full-permutation enumeration agrees with the signature
criterion on13840 compatible,870744 assigned-edge mismatch and48800 Hall cases.
Upstream cap constraints are not assumed by this standalone matching identity.

Independent full-scale checker uses N201's hash-bound CELL-GRAPH routines,
not N202 producer path formulas, to reconstruct all3330 chosen tables and
their digests. It checks every Hall neighborhood or complete partial extension,
canonical pair ordering, fixed sample scope and membership constraints. Every
completed key is replayed with literal physical card positions, covering16296
prefix body cells and8352suffix diagnostics across dependent completions.
Damaged Hall/key certificates are rejected. Producer and checker exit0.

A separate check transports1269 original/global paired tables bit-for-bit,
plus Hall signatures/endpoint sets or completed keys. All agree under the
frozen covariant choice rule. This is relabeling invariance, not new recovery.
The counterexample and covariance scripts import only the independent checker;
they perform no search and bind original report/audit/checker hashes.

The source bank, true u and partial true edges were already exposed/supplied.
This does not rescue any earlier gate. Existing source/flow audits are hash-
validated prerequisites. Exact source/candidate key, table, code/input and
certificate hashes are retained in report/audit/counterexample/covariance.

Sole full1036-cell data/corpus.json is unchanged, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Prefix full[0:floor(2*n/3)) is9IV+679body;348suffix outside completion.
Coordinates remain zero-based/header-inclusive/half-open, body t=fullpos-1.
All actual values were previously exposed; no actual conditional score is run.

The remaining inference problem is choosing membership bits AND a completing
permutation jointly. One possible next approach is lazy matching constraints:
a Hall witness can require some currently mismatching column bits to change,
without excluding all alternate tables. This is a proposed method, not yet a
validated encoding/runtime or a recovered mechanism.

Commands use uv run --no-project python -X utf8 -B followed by
experiments/iv_column_completion/run.py, check.py, counterexample.py, covariance.py.
