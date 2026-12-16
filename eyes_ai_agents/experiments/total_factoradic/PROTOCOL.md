# N100: finite total83-state encoder validity, no new language fit

Freeze BEFOREcalculation. N99allactualoutputs incoherent;its calibrationencoder
used120potentialstates and did not implement the observed83-state bound. New
design hypothesis: keep EXACTN99rightdifference/H={I,rank80}60classes but require
a TOTALencoder over A={lexranks0..82}, forbidding identity/noadjacentcipherdoubles.
No change to N99keys,priorselection,outputs,suffixscores or no-lead conclusion.
Totality for arbitrary plaintext is a DESIGNrequirement, not established Noita
authoring intent;finite messages could also come from partial encoders.

For each classc,compute B_csubsetA of statesg where at leastone nonidentity
operator x in classc yields g*x in A. For any proposed shared mapf:60->chars,
encoder-total iff for EACHcharacter in image(f),union(B_c:f(c)=character)=A.
Decoder f(H*(g_previous^-1*g_next)) is then exact;encoder may choose uniformly
among valid class/operator pairs for requested character. This finite criterion
guarantees arbitrary-length encoding from any Astate,range0..82,andnoadjacent
state repeats. It does NOTidentify a historical map,language or meaningfultext.

Questions/falsifiers: are any individual classes universally valid,can simple
disjoint covering groups construct a totalkey,andhowmany alreadyFROZENN99keys
satisfy this extra criterion? No learning/re-ranking/rerendering of N99candidates.
One separate construction witness proves compatibility ONLY, not authoring.

Budget:60classes x83states x2operators,atmost1770paircoverage edges;lexicographic
GREEDYmatching on classes not already universal,onepass/no backtracking. Try
the4fixedalphabet sizes26/27/29/30 by taking universal singleton groups then
FIRSTneeded disjoint coveringpairs and assigning remainingclasses tocolor0.
If insufficient groups,report UNKNOWN_CONSTRUCTION (greedyfailureNOTexclusion).
Do not select differentmatching/order/alphabetafteroutcome. Record all mapping
witnesses,coverage and atmost83*30character/state certificates each.

Post-fit validity diagnostic: exactly608N99restartkeys (76fits*8)and8sourcekeys,
with references/hashes;selectedrestart flags preserved. Check everyimagecharacter
atall83states. Report total/dead(state,char)pairs+earliestwitness;all4actual and
64selectedcontrol maps separately. Duplicatekeys are NOTindependent successes.
No keyselection by newcriterion, no newtexts/LMscore/inference/fits or actual
semanticpromotion. Source-keyvalidity under120model unaffected by83diagnostic.

Recovery/controls: compare finite coveragebitsets with literalstate actions;
for everyconstructed totalkey,exhaustall83states/allimagechars/ALLallowed encoder
choices for range/nonidentity/exactdecode. 4fixedseed random1000characterstreams
perconstructedkey from fixedstart0confirm arbitrary-word replay. Wrong maps
and emptypools must be rejected by actualvalidity checker. N99candidate actual/
controls receive exactsame postfit criterion and budget,notstatistical p-values.
No meaningful source/originalkeyrecovery claimed from constructed toykey.

Onepass120wallseconds,standardlibraryonly/noHTTP/native/search/LM/oldframework.
Beforeinterpretation independentlyrecompute literalcosets/coverage/pairs/greedy
mapping and every frozen-key diagnostic/stream;real damaged witness guard.
Exact corpus remainsfull1036SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,integrityonly.
No numericplaintext source,headermeaningfact,bodyrewrite,fixture substitution or
broad cipherexclusion. Positions zero-based/header-inclusive/half-open;finite
stateindices and abstractcolorIDs namedseparately. Record code/source/keyhashes,
ledger/manifest/verify. Goal stays full puzzlemeaning/historicalmechanism/key.
