# N75 — one explicit observed-tag 25-wheel cipher, gated language recovery

## Hypothesis and reason, before any new transform/fit

User suggested firstquin as key/state, other2as payload. N73disproved automatic
preservation of existing exactisomorphs, NOTevery tag-dependent cipher. N74does
NOTestablish missingA or NoMoreShuffle. Test ONEcomplete causal model instead
of searching favorable projections: alphabet abcdefghiklmnopqrstuvwxyz (J->I,
25letters, Aretained), shared bijection F:slot0..24->letter, common resetH0=0.
For rawx=25tag+payload, c_t=(payload_t+H_t)mod25, decodedletter=F(c_t), then
H_(t+1)=(H_t+tag_t)mod25. Every firstsymbol ordinary, tagcurrent affects NEXT,
not current symbol. No sign/scale/updateorder/header/alphabetscan or perpanelkey.
CommonunknownH0is absorbable intoF; perpanelunknownH0NOTincluded. This is an
explicit HYPOTHESIS motivated by communitymetadataidea, not creator testimony.
No initialdeckPRNG/ParkMiller/style prior is supplied by N72/N74.

Reversible encoder conditioned on publictags: givenletter, payload=(F^-1(letter)
-H)mod25; choose tag uniformly from0/1/2 plus3ONLYifpayload<=7, excluding any
tag makingx equal previousraw; emitx and updateH. There are always>=2choices.
No retries, externalstate or chosen plaintext exceptions. This uniform carrier
rule guarantees no adjacentraw doubles but does not authenticate historical
carrier generation. Given ciphertext, carrier likelihood depends only on its
payload/previousraw, not the candidate F, so it cannot select letter mappings.
Exact conditioned roundtrip proves compatibility only, not meaning/key recovery.

## Frozen language/optimizer/split/budget

Use pinned Holmes1661bytes (experiments/homophonic_language/resources/en.txt,
SHA256922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0).
Strip Gutenberg START/END wrappers, NFC/lowercase/a-z, thenreplacejwithi and
indexin25alphabet. Record raw/original26normalized/foldednormalized hashes.
Train FIRST70percent; no suppliedNoita crib/sourcepassage/literalkey.
Normalized Markov order3 via count1/2/3/4grams, unigram add.5, recursive lower
order interpolation strength20. Quadgram scores logP(next|previous3), plus
-N*KL(decodedmonograms||trainingunigrams), same frozenobjective as N06 but25
letters. No crosspanel/split fourgrams; prefix counts includeall688chars.
This is a fixed heuristic objective, not a proof of posterior/globaloptimality.

Transform FULL1036ciphercells causally with the fixed decoder; fitting receives
ONLYfloor(2len/3)prefix codes (688), frozenLMweights/unigrams andfitseeds.
No raw/tags/suffix/sourceoffset/plain/key/dataset labels in worker input.
Retrospective348suffix evaluation only AFTER highestprefixscore keyfreeze.
AllNoitadataalreadyexposed, no untouched historical holdout. Statecomputed from
precedingobservedtags eveninsuffix is legalpubliccipherstate, not suffixplaintext
fitting. For predictions mark ANYslotunseenintrainingUNKNOWN, neverfillfromits
arbitrary fittedpermutationentry; preserve all348cells. SuffixLMonly knowncell
fourgrams, no concatenating acrossUNKNOWNgaps, and knownmonogram counts.

Eachfit EXACT8restarts x250000two-DISTINCTslot swaps =2millionproposals.
Restart0initialF maps prefixslot frequencies(descending,slotlabelties) to LM
unigramfrequency(descending,letterties); others uniform25permutations from
Random(seed('start',dataset,restart)). AllfitRNG NumPylegacyRandomState(seed),
two integers: firstuniform25, seconduiform24 adjustedpastfirst; then uniformU
EVERYproposal, even if delta>=0. Temperature15*(.5/15)^(step/249999); accept
delta>=0or U<exp(delta/T). Quadgram/monogramcache updates exact, fixedfinite
loops/no nativecipher solver/time/conflictcap. Record acceptedcount, RNG64bit
schedule checksum (NOTcryptographicreplayproof), initial/best/finalkeys+scores,
checkpoints every1000proposals and exactcount. Initialkey eligible, firststrict
best proposal perrestart, finalhighestindependentlyrecomputedprefixscore across
8bestkeys/tieearlierrestart. NOsuffix/knowntruth selection/refinement/newseeds.

Schedulechecksum starts14695981039346656037, foreachproposal inrngdraworder XOR
first+1 thenmultiply1099511628211mod2^64, sameforsecond+1 andfloor(U*2^53).
Incrementalcaches checked at allcheckpoints, independentlyrecomputefinalkeys.
Libraries NumPy2.5.4/Numba0.68.1, source/usednativebinary/versionhashes saved.

## Fresh positives, admission, target and controls

Seed(role,i,r=0)=first4SHA256bytes big-endian of
N75|2026103075|role|i|r masked31bits. Fourfresh F=Random(seed('key',i)).sample25;
carrierRandom(seed('carrier',i)), no retry/coverage replacement. Positives0/1:
Holmes final20percent passageoffset0/3000;2/3:Frankenstein source
experiments/reserve_plaintext/resources/frankenstein.txtSHA256
2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42,
same normalizationJ->I,offset240000/250000. Canonicalninepanellengths,1036cells.
Sourcesalreadyexposed,newdomainseparatedkeys/passagesnotnewauthors. All4finish
samefullbudgetevenifearlygatefail. Suppliedtruth NEVERinputtooptimizer.

ALL4must recover>=90percent exactchars BOTH688prefix and348suffix(UNKNOWNnot
correct), beatconstant-mostcommonTRUEletter baseline on BOTHpartitions, and
conditionedontagsmechanicalroundtrip must replayall1036. No full25key uniqueness
claim: unseen slotsunknown and uniformcarriers free. IndependentauditALLgates
BEFOREactualadmission. Anyfailedgate=>ZERONoita/controlfits, stopwithoutretuning.

OnlyafterALL4pass: actualdataset4 and SAME16N44rawcount/context/copy-preserving
controls dataset5..20, regeneratedfrompinnedconditional_gapmask+N44resultindex.
Eachsame2millionproposalprefixfit. No newsource/variant, finishall17regardless
of score/text. Max21fits/168restarts/42millionproposals; atfailedgateonly4fits/
8millionproposals. Controlfitsnotindependentnewmessages; nosignificancepvalue.
Descriptive frozen suffix specificity ranking availableONLYif ALL17datasets
observeALL25codesinprefix; otherwise mark unavailable, no fill/retune. A lead
requires coherentallnineplaintext+independentsupport and suffixscorebetterthan
all16controls ANDconstant baselines, notisolatedfragments/trainingrank. Nocipher
exclusionfromincoherentresults; noautomaticfullgoalsuccessfromevenstrongscores.

## Preflight and independent audit / falsifier

128mechanics fixtures test SAME25/83encoder directly:
Random(seed('mechanics',i)) draws F25
then100uniformletters25 andcarriers. Independentreplayencoder/decoder/no doubles/
allowedtagcounts/roundtrip. 128smallscore/cache fixtures alphabet5, source300
uniformletters5;3codeprefixrows lengths12/13/14uniform5; randompermutationkey
and2distinctswap slotsfromSAMEseed('score',i). Independentliteralfullscore delta
andcache/accept/reject/checkpoint checks. First32scorefixtures exhaustall5!keys
toverify literalobjective andselection, not a full25letterglobaloptimalityproof.
16short2restart/200proposalruns overthesetinyinputs, exactscalarreplay RNG/
initial/best/final/checkpoints/checksum/selection. Eight realartifactnegatives:
wrongstateupdate/illegalcarrier/nonbijectivekey/wrongscore/cache/malformedworker
input/budget/unseenfill-asprediction. No syntheticfixture substitutesforcorpus.

Checker importsNOproducer/fitter: rebuildsources/allLMconditionals/modelhash,
positives, prefixonlyworkerkeys/arrays, everyretainedkey/literalscore, raw/tag/
causalstate/code/prediction andknownmask, allgates BEFOREtargetfits, control
constraints, objective/seed/budget/checkpointselection andconditionedroundtrip.
Allshortschedules fullyreplayed; doesNOTreplayeveryfullproposal/proveglobal
optimality/authenticatehistory/semantics/no possiblesidechannel. Same-agent
independentimplementation, not human replication. Falsifier: cache/scope/source/
key/counter/admission/UNKNOWNviolation=>INVALID_TEST, notcipherexclusion.

data/corpus.json solecanonicalanalysiscorpus/FULL1036/SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276,
positionszero-based/header-inclusive/half-open. N73N74unchanged; noHTTP/oldcode
execution/delegation/OSchange. Writersrefuseoverwrite; exactinput/key/code/state/
model/libraryhashes+fullfailures/text/limitations, ledger/reviewedmanifest/verify.
Fullhistoricalmechanism/key, meaningfulallnineplaintext and independently
distinguishingvalidation remain the actualgoal, not replacedbythissinglemodel.

Pre-execution seed/checkpoint clarification: fullfit dataset IDs0..20use
seed('start',dataset,restart)/seed('fit',dataset,restart). Tinyshorts use
seed('short_start',i,restart)/seed('short_fit',i,restart), samefreqinitforrestart0.
For scorefixtures drawtraining, code rows, keypermutation, firstslotuniform5,
seconduniform4adjustedpastfirst, inthatorder. Mechanics RNG drawsF, then100
letters, thenallcarriersfromSAMErng. Checkpoints at every1000proposals ANDlast
proposal, independently recompute cachedcurrent/best atthese checkpoints.
Beforeactualadmission writeimmutable4plantcalibrationindex and run standalone
check.py --calibration in a separate process; itmust verifyALL4gates BEFORE any
target/controlworkerinput is written. Finalauditbindsthatimmutableindex/audit.
