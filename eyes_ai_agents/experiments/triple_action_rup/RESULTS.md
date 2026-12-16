# N728: certified shared-board nine-card triple obstruction

**All nine cases independently checked by reverse unit propagation (RUP).
The common-initial-board moving-triple geometry cannot satisfy all four
hypothesized equal-input words. This is not a solution of Eyes.**

## Exact scope and logical chain

Assume83distinct tiles plus blank occupy84unordered triples of9card identities,
with one shared initial tile/blank layout. Emissions move a tile to the previous
blank by swapping. An ordered9-card head identifies the current blank by its
first3card identities, and an identical input word applies the same sequence
of fixed position permutations. Thus the two head histories differ by one
fixed card permutation throughout a repeated word. Literal output swaps
determine initial-slot token maps; their static triple chart must realize all
four maps through S9card permutations.

N723's exact cycle inventories leave only1^6+3 or1^5+4 for the stutter. N725/726
certify that all924placements reduce to nine root012-preserving action cases.
N727 gives an independent Boolean encoding for each case. An independently
regenerated CNF has no solution exactly when that fixed-case geometry has none.
The saved Glucose proofs add only clauses checked as consequences by RUP,
culminating in contradiction. All nine proofs now pass.

The contradiction already holds WITHOUT restricting input alphabet size,
stable-extraction move recipes, common initial head ORDER, or full physical
prefix histories. Different initial head orders alone cannot repair this
necessary geometry. Other initial tile layouts per message, different header
semantics, different carrier/readout rules or different equal-input policies
are outside the proof. Observed isomorphs remain observations; this does not
establish that any particular equal-plaintext interpretation is true or false.
General GAK/XGAK and the historical Eyes mechanism are not excluded.

## Certificate verification

Same nine DIMACS/DRUP artifacts asN727; no refit, changed clauses, new native
search or enlarged proof budgets. New array-based watched-literal checker
compiled by Numba, with no SAT backend called during proof verification. Ignore
deletions while retaining only original/previously validated clauses; negate
each proposed learned clause and require a unit-propagation contradiction,
then roll back temporary assumptions. Require explicit empty clause or initial
unit conflict.500000line/300s cap per proof; all finish below both.

|Case|Proof lines including deletions|Four-thread verification seconds|
|---|---:|---:|
|0|208157|62.787|
|1|44499|4.019|
|2|154671|38.333|
|3|63056|6.118|
|4|88912|15.860|
|5|36791|3.305|
|6|41577|2.829|
|7|12151|0.540|
|8|14118|0.624|

Total 65.698s including calibration; NumPy2.5.4,
Numba0.68.1,llvmlite0.50.0. Exact JIT cache hashes are recorded.
The original Python checker independently agrees on six entire proofs.
Before saved-proof evaluation,256random small CNFs were exhaustively checked
for satisfiability and compared with both proof checkers, plus invalid-proof
and non-unit contradiction controls. Post-evaluation independent audit exhausts
27525local RUP inference queries using naive repeated clause scans, agreeing
with the compiled watched-literal checker. No inference discrepancy found.

N727's independent semantics audit also passes:320tiny chart/action cases,
43690counter assignments, both full2072-cell physical positive assignments and
one unknown source geometry witness. Unknown recovery of the second source
still fails; the exclusion here rests on explicit checked logical certificates,
not on a timeout or a recovery-based statistical inference. N727's original
proof-verifier failure remains recorded unchanged.

The parallel driver execution wrapper reported exit1 after writing all checked
receipts. To resolve reliance on that exit status, a separate sequential replay
with no SAT backend/thread pool regenerated and checked ALLnine proofs again,
finishing in 99.675s. See recheck.json/recheck.py. The independent
auditor and clean sequential command both complete successfully; no failed
wrapper status is used as proof evidence.

## Inputs and boundaries

Sole actual corpus data/corpus.json1036; all retained, while four selected
relations are a necessary subset of constraints. Raw0based/header-inclusive/
half-open: E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50). Raw first symbols were processed
as ordinary emissions from a shared initial board. All data previously exposed;
no blind prediction, language, crib, recovered key, message or game authorship.

ResultSHA256 `06553431cac65d81018f16c54f3d0da5a03c7c11c09b1e96d9bb4c71c9e662c0`;
auditor `14f43eac4e85529852fbd5e914be36c42a0863c5deccae467ef932d400f55d91`;
semantic-auditSHA256 `bb734fd7c3284913cc561f0ee151e7872e677f4c36ff36923e96024b1d69ce61`;
sequential-recheckSHA256 `d10fe462fb94dd6ab7067d5cbb5def1d7ebc218a3b85372e608251adb6a2f2ca`.
Every original/proof SHA256 is in per-case receipts. Checker, code, input,
compiled-cache and canonical-coverage hashes are recorded. Read PLAN.md.
No old workspace executable dependency. Future work should distinguish which
assumption fails; adding physical constraints to this same rejected projection
cannot rescue it. The puzzle remains unsolved.
