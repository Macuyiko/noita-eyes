# Arbitrary37-position read sets remain unresolved

The finite first-hit search does not decide whether N633's two-hold
construction can use37 scattered read positions. Both fresh physical
controls and the target stop at the20-million-candidate cap, with no
complete assignment or complete exclusion proof. This neither strengthens
nor weakens the earlier contiguous-window bound.

Exact scope:83 cards,81 unit-rotating active positions, two holds, common
arbitrary initial layout, arbitrary shared head set S with |S|<=37,
raw0 external and1027 payload outputs. No plaintext equalities, language
or alphabet claim. Hold releases/routing are omitted, so even SAT would
establish only necessary first-hit compatibility, not a working cipher.
Arbitrary S absorbs a change of coprime rotation stride through coordinate
scaling; noncoprime strides and other payload framings are not tested here.

The search assigns each card one distinct initial active/held position.
An active position q requires S to contain(q-t)mod81 for all first-output
times. A held card contributes no heads but cannot emit at time0. The
first E1 payload card is anchored at active0 by a common coordinate shift.
States are(remaining cards,used positions,head union); the DAG can certify
a completed negative search, as in the older N166 method. This experiment
uses only first occurrences and permits two holds; it does not inherit
N166's all-occurrence exclusion.

| Case | Status | States | Candidate tests | Search seconds |
|---|---|---:|---:|---:|
| Physical source634000 | UNKNOWN |151527|20000000|3.011|
| Physical source634001 | UNKNOWN |163038|20000000|4.707|
| Target h1 | UNKNOWN |131218|20000000|5.148|

Every case uses the same250000-state,20000000-test,120-second-safety
budget and branch ordering. The test cap binds, not the state cap or
wall safety. These are not120-second timeouts. No unchanged budget
extension, new target cap or reseeding follows. State-count differences
are not a target signal or evidence of greater compatibility.

Sixteen n5/L3/two-hold cases match literal enumeration of all120 initial
layouts and read-head subsets:1920 layouts total. The independent checker
also verifies complete tiny UNSAT DAG branches/empty leaves or literal
SAT first-hit assignments. This tiny oracle tests the necessary relaxation,
not full cipher dynamics.

Two fresh sources use arbitrary37-head sets, arbitrary common decks,
unit rotation and hold routing by read-position parity, with target h1
panel lengths. They are generated without coverage conditioning; their
literal keys independently prove first-hit feasibility despite the search
returning UNKNOWN. audit.py regenerates2054 outputs using unrotated
registers, verifies source/input/key hashes and normalized true positions,
and checks all full-size status/limit/root accounting. It does not domain-
replay the large partial DAGs; none has a complete root or proves exclusion.
Closed partial-node counts are151515,163026,131202 respectively, retained
as incomplete diagnostic artifacts only.

All1036 data/corpus.json cells loaded; h1 explicitly models1027. All data
previously exposed, raw coordinates zero-based/header-inclusive/half-open,
local time=raw-1. No native solver, full key fit, predictive reserve or
statistical significance. Exact source/input/key/plan/code/artifact hashes
are in the receipts. Bindings:

- result.json:
  `bb22235c713470e8c33073b3679a416d0ab7996579bb768e8984d1d556547bd4`.
- Independent audit.py:
  `06e9b724e52c18bd59983de67e4810310051ab8899a258c3d1ff70e0b8d42240`.

Scattered37-position read sets remain open. A revisit needs a different
head-set/coordinate inference or an independently identifying construction
clue, rather than an unchanged larger DFS limit or an incomplete DAG
presented as a negative result.
