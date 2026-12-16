# N731: certified geometry conflict for words0/1/3

**Words0(E2repeat),1(E4–E5),3(E1–W1stutter) are jointly impossible in the
shared-board nine-card triple geometry. Word2(E4–W4) is not needed.**

Fresh unguarded CNFs use only these three maps. N727 encoder copied byte-for-
byte: two unknown card permutations and one fixed canonical stutter action.
The stutter-alone cycle restriction still gives the same nine complete cases.
No selector clauses, learned clauses, four-word proof, extra gauge or added
cipher assumption transferred. A SAT case would have falsified the proposed
smaller core; every case instead returnsUNSAT with a fresh saved DRUP proof.

Every actual CNF22206variables/116611clauses. Nativephase 85.959s,
whole driver 86.557s, max16caseprocesses,180s nominal total cap and
fresh2/8/32/128s rounds. Native work started after N730 phases finished.

|Case|Original proof lines|Checked additions|Verification seconds|
|---|---:|---:|---:|
|0|239000|131025|120.219|
|1|47134|20929|4.237|
|2|197715|106064|77.466|
|3|60965|30361|7.769|
|4|86033|44381|16.387|
|5|39749|18142|6.547|
|6|40533|19343|4.626|
|7|6326|1591|0.462|
|8|12549|3336|0.697|

Allnine pass independent regenerated-CNF and N728compiled-RUP checks, within
500000additions/300s per case.730004original lines reduce to375172additions
after removing deletion instructions. This is sound because retaining already
entailed clauses can only strengthen unit propagation. Original compressed
proof/hash and separately hashed addition-only proof are both retained.
The fresh formulas, not the old four-word formulas, are the proof premises.

Unchanged320tiny encoder fixtures rerun; independent prior semantic checks
bound to identical encoder bytes. Both full physical true-source charts satisfy
every new clause. An additional preexisting unknown-source1 geometry witness
is projected into this three-word model and every clause checked. These are
calibration, not new blind key recovery. There is no timing/statistical claim.

Native driver wrapper reports exit1 after full proof receipts; independent
proof/semantics auditor completes allnine checks and exits0. No reliance on
native return status alone. No physical key or actual plaintext recovered.

All actual analysis uses sole data/corpus.json, all1036symbols retained.
The selected partial-map constraints are a necessary projection, not substituted
corpus data or a full physical cipher model. Coordinates raw0based/header-inclusive/
half-open. Word0:E2[40:71)~E2[75:106); word1:E4[58:90)~E5[59:91);
word2:E4[69:102)~W4[72:105); word3:E1[34:50)~W1[34:50).
All are equal-input-word HYPOTHESES, not observed plaintext. Shared initial
tile/blank board on84three-subsets of9cards, initialq0=012, rawfirst symbols
ordinary emissions. Relative card actions inS9. No language, inputalphabetcap,
physicalhead histories, 80move legality or common initialhead order enforced.
All data exposed; no blind prediction or statistical confidence claim.

Only words0/1/3 are imposed here; word2absent. ResultSHA256
`408921fd54fa191d963281d28619f4a1ec80cbe07549111eaa9f4e9bdc4f278d`; auditor `78d3b3875769e6e1632fa1845a0b1c2b13aa39b6c584ddff3af5d0848a1c2d51`;
independent regenerator `04389cf0b4ca9f9627e8ab29a6c3ae71ead75d09a5e9e990552da22a8ad84e7e`;
RUPchecker `2e14d964c40150a142e5ad3a9c95cbe8336f03148f08a9cdd8bbd45a68527f6f`. Canonical-case/CNF/proof/input hashes
in receipts. Read PLAN.md. Inclusion-minimality additionally needs proper-pair
witnesses, supplied separately by N732; native cores alone do not establish it.
