# N708: joint partition and same-panel position history

Frozen2026-11-13 before evaluation. Prior N707 rejects the N706 partition,
not the recipe family. Refit with the missing exact E2 position condition.
Same27triples+2individually fixed auxiliary symbols, all four hypothetical
relative C3 word maps, full1036body normal-card taboo, physical entry-card
constraints. New: enforce equal selected deck positions throughout
E2[40:71)~E2[75:106), using deterministic swap history between their entries.
Face-offset histories and cross-panel position histories remain untested.

Use the latest guaranteed-normal output before position40 as an anchor. Its
card is the pivot after that operation. At this anchor set position carriers
R(c)=c and root=class(anchor); the actual arbitrary deck order is a bijective
renaming of carriers and cannot change later carrier equalities. Track current
head. For normal output c, emit carrier R(c); update R(head)=R(c),R(c)=root,
head=c, with c!=head. Auxiliaries leave state unchanged and emit sentinel27;
the original raw maps already require aligned auxiliaries individually equal.
Thus resetting carrier names at this anchor loses no same-panel position
equality information. Prefixes earlier than anchor need not be modeled again.
This is N707's exact carrier induction, not a model of plaintext or a shorter
analysis corpus. All1036 ciphertext symbols still constrain the chart/taboo.

Falsifier: native INFEASIBLE for this bounded necessary model (no independent
UNSAT proof). UNKNOWN is not an exclusion. Compatibility still needs face
offset equality and cross-panel physical histories; it is not a recovered key.
No fixed partition, hints, old parity cuts or language assumptions supplied.

Recovery: two fresh genuine full-recipe1036-shape sources708000/708001 with
shared selectors at all four windows; same configuration/budget as target,
known keys withheld from fitting. Both must yield compatible witnesses before
actual search. Independently replay full source histories and verify truth
retains every cut and new condition. Retain12tiny partition/orientation oracle
cases. Add64fixed-chart tiny native rank-history cases:32identical position
words,32unselected random comparisons, n2..4; exact physical deck replay gives
each verdict. No filtering negatives into artificial success. Independently
exhaust n2..4 all decks/length4 selectors/normal anchors to prove anchored
carrier equality patterns match physical positions, including auxiliaries.

Budget180sec per full phase, max64fresh calls,16workers,seed708, no hints,
default presolve; each tiny native encoding check5sec1worker. Save progress
logs and emit search-start events live; retain final branches/conflicts and
time before search. If controls fail/timeout, no target run. No parameter
retuning/restarts after evaluation. Entire actual data previously exposed,
no untouched holdout or meaning claim. All coordinates zero-based/header-
inclusive/half-open, body[1:L). Exact input/code/key hashes and ledger afterward.
