# N739: repaired conditional ordered-pair exclusion certificate

The frozen nine-card ordered-pair representation is independently excluded under the four stated repeated-input hypotheses.
No plaintext, language, historical mechanism or general GAK/XGAK exclusion.

## Exact unchanged scope

N692/N693/N694same68-main-label injection into72off-diagonal ORDERED pairs of
nine hidden cards. The four relative maps act by one permutation on both card
coordinates, under hypothetical identical input words E2[40:71)~[75:106),
E4[58:90)~E5[59:91),E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
All1036sole corpus cells underlie the maps; map domains26/28/27/11retain only
the forced main68component. Other labels are not silently substituted into a
different benchmark. Coordinates raw0based/header-inclusive/half-open.

The complete canonical stutter types are1^6+3,1^5+4,1^4+2+3,1^4+5; the same
global coordinate-swap gauge as N692is retained. No new physical recipe, initial
head, alphabet/language assumption or additional alignment is introduced here.
An exclusion says this representation and all four word hypotheses cannot
jointly hold. It does not identify which word assumption is false or reject
unordered13-card pairs,9-card triples,other carriers or general deck ciphers.

## Concrete repair and results

N693's old ORToolsDRATproof remains rejected. N739uses a different proof producer,
Glucose4(g4),whose later N727/N728pipeline had been calibrated, on the EXACT
frozen1471variable/185624clause CNF. No extra solver seeds/backends or changed
clauses selected after evaluation. Native full statusUNSAT in
52.089s, stats `{'restarts': 1567, 'conflicts': 976357, 'decisions': 1192663, 'propagations': 124714871}`. Proof lines1924148.

* Independent watched-literal RUPchecker: `UNKNOWN_PROOF_BUDGET`,
  300.008s. Deletions are ignored soundly by retaining proved
  clauses. No RUPacceptance inferred from a native solver verdict.
* Separate upstream native drat-trim checker: `VERIFIED_DRAT_UNSAT`,
  116.357s, exit0. DRATacceptance establishes
  UNSAT without claiming this checker separately labels every step as RUP.

The additional native checker was specified before its outcome in
ADDITIONAL_CHECK.md while the RUPcheck was running; same proof/formula,300s,
no new search. Both outcomes retained. A false empty proof on a satisfiable
formula is rejected. Native solver cap180s, RUPchecker cap300s/2million lines,
native checker cap300s. The proof backend is one single-threaded g4instance;
this is certificate production, not a CP-SATrecovery run. N694's separate
16thread CMSnative rejection remains an independent previous result.

## Calibration and audit

All8small fixtures agree with the exhaustive historical oracle:4SAT/4UNSAT;
all4new tiny proofs independently pass. Both full EXPOSEDpositive CNFs return
SAT, every model clause and ordered endpoint map replays. SATcalibration runs
without proof mode to avoid N693's SATproof-shutdown defect; no failed process
is called successful. New driver exits normally. One checker import-cache
setup error was fixed before any native calibration, with no formula change.

The frozen N693independent semantic auditor regenerates all11formulas,
checking560102clauses, metadata/canonical types/indices. The new
audit replays every SATmodel and small proof, binds the large proof/artifact/
checker-log hashes, and re-derives every actual map from data/corpus.json.
It does NOT claim an extra redundant full proof replay beyond the two reported
independent checkers. Large-check receipts and full logs remain available.

Timing deviation: PLANasked raw-map rederivation before native search. The
driver regenerated CNFsemantics first; a separate raw-map comparison was then
performed DURING the native run and repeated by the final auditor. It agrees
exactly. No map/clauses/selection changed based on the result. All inputs,
native rejection and controls already exposed; no blind discovery/prediction,
statistical comparison or unknown-key recovery claim.

CNFSHA256 `1f0342aeddb24620ab698c92533b0ce14cf3f8318a8bd5d369bceec840163ca2`.
New proof gzipSHA256 `801eb90a39281954e3b770258349b542e8b184125f029d976a72026f682c8c28`.
ResultSHA256 `89e7f9705afa3aa24f2c2cab0aab83eb6732f13c71d40e10028cacb594739fbe`.
Native-checkSHA256 `b0b7ef51502c11ba48d5585a3f772eebd744bacd0924c5959cbf6ec4c29f7735`.
AuditorSHA256 `e0cb535b1a6676fc17f528f71e37697ec58676b312653897fbfc6f9c6ed104ad`.
Exact code/checker/source/model/proof/log hashes retained in JSON receipts.

Binary-packing rereview during this turn found no unresolved payload field:
N373/N379already cover canonical inversion and the discarded low digit. No
storage or language fit was rerun. Public repository/wiki browsing supplied no
new parameter or input used in this certificate experiment.
