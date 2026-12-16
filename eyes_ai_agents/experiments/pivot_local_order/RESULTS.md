# N748: local order obstructions and forced pivots from pair cycles

**A simple cycle of pair outputs forces its final pivot and an equality of
decoded commands under the sorted-position pivot construction.** An exact local
order checker also rejects18/670 exposed word-compatible geometric charts that
passed the old star rule. All18 rejections reuse one source window and one
normalized obstruction; they are not18 independent signals. No actual Eyes
chart, key, plaintext, language, or family exclusion is supplied.

## Scope

Same N735 rule: select two nonpivot positions i<j, emit their unordered card
identities, then0<-i<-j<-0. Five auxiliary inputs leave the cards unchanged.
This concerns the decoded position-pair commands; it does not establish any
letter mapping, or equate plaintext letters in a more general homophonic model.
The four repeated-input hypotheses remain hypotheses. Other orientations,
card-changing auxiliary steps, or different readouts are outside these claims.

## Cycle lemma and proof

Let distinct card identities v0,...,v(k-1), k>=3, give consecutive normal
outputs

    {v0,v1}, {v1,v2}, ..., {v(k-2),v(k-1)}, {v(k-1),v0}.

If this word is physically realizable, then:

1. Its final pivot is v(k-1).
2. Every command in the word uses the same lower selected position u.
3. The second and last decoded position-pair commands are equal.
4. The next normal output cannot contain v(k-1).

For each edge before the last, the next edge forbids putting their shared card
in pivot. Hence the lower selected card must be vi, leaving v(i+1) in its
position u. That same lower position is reused at the next step. At the second
step, its higher selected position w satisfies u<w; old pivot v0 moves to w.
No intervening edge selects v0. At the final edge, v(k-1) is at u and v0 at w,
so v(k-1) enters pivot and the selected positions again equal (u,w).
The argument includes an initial pivot inside or outside the cycle. Static
auxiliary outputs may be interposed without affecting it.

For example, outputs ab,bc,cd,da force pivot d, so a following de is impossible.
This is the obstruction actually found in the saved candidates. Another
discovery example ab,ac,ad,bd,cd is impossible by conflicting initial-position
inequalities. All five outputs can be distinct: no repeated pair is required.

The independent inverse-position checker tests13072 initial heads across cycle
lengths3..13, including all initial orders with one unused pivot for lengths
3..6 and1024 thirteen-card random orders for each larger length. All1525 legal
cases satisfy all three command/pivot claims. These are checks of the proof,
not its completeness argument or independent Noita observations.

## Exact local inference

For any short proposed pair word, enumerate the initial pivot among used
identities and, if possible, one unused identity. Branch over which selected
card is lower. Track each card's symbolic initial position through the literal
three-cycle. Every branch adds a strict order inequality between two initial
positions. A cycle rejects that branch. An acyclic order has a topological
ordering that supplies a literal initial head, making the test constructive
and exact. Untouched cards can be inserted without changing relative order;
only one initially unused pivot identity is relevant.

The discovery pass exhaustively classified all7776 length5 words over the six
pairs of four cards:2646 feasible,1104 infeasible without adjacent doubles,
624 of those beyond the old common-card repeated-pair rule. These counts were
already exposed before the frozen evaluation, not heldout discoveries. Another
64 deterministic random words on up to six cards agree with exhaustive head
enumeration. The two known full source charts pass all local windows.

## Pruning on previously saved compatible geometry

Reused N737source737000 and its670 saved SAT charts. Every chart admits all
four geometric relative-action maps; they are not full physical keys. All9
source panels and all five-normal-output sliding windows are checked, with
static auxiliaries conditionally removed and original raw coordinates retained.

* Old global star rule rejects0/670.
* New exact length5 local-order rule rejects18/670 (2.69%).
* All18 use W4 source raw positions[56,58,59,60,62], interval[56:63),
  normalized pairs01,12,23,03,34: a four-cycle followed by an edge containing
  its forced final pivot.

These are exposed, selection-biased charts from a prior failed physical search.
The18 charts are distinct, but the one repeated local event is not replication.
This fraction does not estimate actual key-space pruning or statistical
significance. It is modest added pruning and does not by itself justify another
unchanged full fit. Actual chart recovery was not attempted. Both known full
1036-cell sources pass, but this is retention, not unknown-key recovery.

## Independent verification

An auditor imports no producer. It replays2118 saved feasible local words using
inverse card positions; the single infeasible word type is independently
excluded over every initial order with one unused pivot. It reconstructs every
source window and independently reproduces all670 candidate verdicts, the old
star verdicts, exact raw rejection coordinates, and2680 relative-map extensions.
It also replays2072 known full source cells, both five-output discovery examples,
and the cycle-lemma checks. Audit PASS.

The initial finite run took3.089s. Witness serialization was then added for
independent verification; the unchanged deterministic test reran in3.033s with
identical670 verdicts. No model, budget, window length, or search parameter
changed. No solver or parameter fitting occurs in either run.

The sole complete corpus data/corpus.json is read and hash-bound. Source data
are explicit calibration material, not replacement corpus data. Raw coordinates
are zero-based/header-inclusive/half-open, and every normal-subsequence rejection
carries original positions. Plan/code/corpus/source/candidate/local-witness
hashes are in result.json, with result/auditor hashes in audit.json. All actual
data were already exposed; no blind prediction or plaintext inference follows.

The potentially useful next step is to test whether forced pivots from local
cycles add identifying constraints to the relative maps between repeated
passages. That is a new, untested inference question, not a recovery claim.
The puzzle remains unsolved.
