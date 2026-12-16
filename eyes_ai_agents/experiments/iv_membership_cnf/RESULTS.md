# N189: joint unknown-top conservation encoding validated

The joint unknown-top/arbitrary-reserve membership CNF passes exhaustive tiny
semantic checks and every clause of four supplied-key source witnesses. It
has204162 variables and2605283 clauses per full-sized source. This is encoding
validation, NOT blind key recovery, target compatibility/exclusion, language
evidence or a solution. No native solver call or actual target CNF was made.

## Model and clause equivalence

N188's IV model has a common83-card reset, first raw IV swap/no reserve update,
non-top body emission/swap then one arbitrary82-reserve permutation, shared
selector support<=30. All cycle partitions are permitted. Body constraints
are G^t(token_u[t])in A on the82 non-u tokens. No letter map/crib is assumed.

The joint encoding embeds these tokens into83 labels with inactive fixed
dummy u. One-hot Z selects u; one-hot rows AND columns P specify a permutation
G. Z[u] implies G[u]=u and M[0,u]=0. A is M[0]. Conditional raw-derived units
Z[u]=>M[t,token_u[t]] cover all83 candidate u, including identity IVs. Other
fixed reserve tokens/cycles remain allowed. Deleting the selected inactive
dummy recovers N188 exactly; embedding any N188 key supplies this joint key.

Conditional equivalences P[x,y]=>[M[t+1,x]=M[t,y]] implement G powers. Since
G is bijective, every layer's number of active tokens equals |A|. Each layer
receives a complete prefix-threshold counter and at-most30 bound, and its
final thresholds1..30 are linked to layer0. These constraints are entailed by
the permutation recurrence and initial bound; the extra copies change
propagation opportunities, not model feasibility. No speed/recovery improvement
is established here.

For counter y=D[i,k], a=D[i-1,k], b=M[i-1], c=D[i-1,k-1], the four clauses
encode y iff a OR(b AND c). D[i,0]=TRUE, D[i,k>i]=FALSE. Induction over i
makes every auxiliary threshold uniquely determined by primary M values.
The local16-row gate truth table and scalar prefix counts check that argument;
not every auxiliary Boolean assignment of a full counter is enumerated.
Constants, duplicates and tautologies are simplified in frozen clause order.

## Independent checks and sources

All12288 primary P/M/Z assignments for degree2,T2,cap0..2 are checked against
the semantic model after deterministic threshold extension.64 additional
random degree3,T3 assignments,128 standalone counter vectors, and all16 local
gate truth rows pass. These checks include false primary models; random
assignments are not planted positive recovery tests.

Fresh189001/189002 supplied sources draw arbitrary83-card decks, random82
reserve permutations,30 active positions, random IVs and uniform active
choices at original lengths.189101/189102 global relabelings transport keys.
No rejection/coverage conditioning, native search or source-language selection.
These are two sources and related views, not four independent replications.
All joint normalized keys and exact physical C/R/S hashes are retained.

Each source prefix yields56357 conditional units:83 candidate tops x679 body
cells, duplicates retained. Each full source schema has204162 variables and
2605283 clauses. Independent regeneration verifies EVERY10421132 clauses
and exact CNF/witness/input hashes across four views. It allocates variables
with tables rather than producer formulas, constructs memberships by inverse
images rather than forward powers, and checks scalar threshold counts. It
imports no producer, encoder or N174 codec. Both commands exit0.

2054 original physical source body cells and all source/global key/RNG/row
bindings are independently reconstructed. Six malformed permutation/active
dummy/membership/threshold/omitted-clause/reordered-clause artifacts are
rejected. Exact per-view hashes are in report.json; audit.json binds the
report and checker. This verifies supplied-key clauses, not unknown-key
capability, native-runtime reliability or native UNSAT proof support.

## Corpus and boundary

Sole corpus data/corpus.json SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
all1036 cells loaded. Source constraints use679 cells full[1:floor(2*n/3)),
body t=fullpos-1, zero-based/header-inclusive/half-open, maximum t89.348 suffix
cells are not fitted. Actual data previously exposed. Only actual geometry
is computed; actual/control CNFs and solver fits are UNRUN. No comparative
control score/p-value or new model exclusion.

N49's ordinary-first encoding validation and N50's failed native recovery
remain unchanged. N189 adds the IV framing, joint dummy-top embedding and
all-layer conserved counters; its correct encoding cannot rescue those old
failed searches or establish that the new search will work. A separate native
runtime and fresh unknown-key decision gate is required next. Puzzle UNSOLVED.

Commands (both terminal exit0):

```
uv run --no-project python -X utf8 -B experiments/iv_membership_cnf/run.py
uv run --no-project python -X utf8 -B experiments/iv_membership_cnf/check.py
```
