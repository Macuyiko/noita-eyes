# N99: fixed H2operation quotient plus calibrated homophonic language decoding

Freeze BEFOREpreparation/fitting. N98rules out simple<=30operator statewalks,
not a many-operators-per-letter model. This is a DIFFERENTexplicit relaxation,
not a rescue/rewrite. It asks whether its ONEpredeclared60class representation
supports a coherent shared homophonic language map with frozen suffix prediction.

Codec fixed fromN98: lexrank six-symbol states;use full0as proposedinitialstate,
forfullt>=1delta_t=g_(t-1)^-1*g_t. H={I,s},s=W1full0rank80;class=rightcoset
H*delta,60classes canonically numbered by minimumlexrank. No orientation,
subgroup, alphabet order, header, clock, phase or quotient search. This uses
N97firstsymbol pattern as hypothesis, not metadata fact. Fit ONEshared map
f:60classes->characters;multipleclasses percharacter permitted. All1027body
cells decoded;9firstsymbols treated as initializationdata, not plaintext.

Complete abstract encoder:choose a class from a character's fixed pool and
one of its2operators (exclude identity toavoid rawdoubles),multiply currentstate
on the RIGHT,emit lexrank. These carrier/phase choices are extra entropy, not
free historical proof. General model can emit0..119states;actualonly0..82.
No83range-constrained carrier method is established by this relaxation. Mapping
cost60log2alphabet bits plus rule/representation/selection costs;carrierentropy
at most1phasebit/letter plus homophone-pool choices. Even readableoutput needs
full independent mechanism/meaning evidence before claiming solved.

Fourfrozenmodes:English a-z with/withoutspace;Finnish a-z+äöå with/withoutspace.
Reuse N06EXACTlanguage-family resources/builder and scalar Counteraudit, NOTits
rawglyph results or key. Raw en/fi bytes receipt-pinned. First70%normalizedtext
trains fixed interpolatedorder3Markov+monogramKLobjective;next10%sanity;final20%
syntheticparagraphs at offsets0/3000. These passages/LMfamily already exposed in
N06;fresh domain-separatedkeys/carriers, not blind prose. No target crib.
Freeze new numerical modelarrays/runtime hashes before any fit;no score tuning.

Split:bodyarrayjcorresponds fullj+1. Perpanelfullcut=floor(2*n/3);trainingbody
full[1:cut),679total;reserved full[cut:n),348total. N98last10split is NOTused
for this experiment. Allraw1027body codec computedcausally;prefix worker input
needs only rawfull[0:cut), never suffix/rawheader/privateplaintext/key. Fitter
gets ONLYclassPREFIXsegments/modelweights/algorithmseed. No ngram across panel
or train/suffix boundary. Allactualdata historically exposed;retrospective split.

Fitter:extract ONLYN06gram_score/trial_delta/anneal kernels,change hardcoded83
to60,cacheJIT. Exactly8restarts*250000proposals=2million/fit,80%singleuniform
reassign20%swap,T15->0.5,resourceunigraminitialization. Same allfits. Firsthighest
training objective wins;allrestartkeys/scores retained. Worker600wall safety
checked betweenrestarts,parent660ownedtreekill/reap;UNKNOWNnotexclusion. Freeze
worker JSON BEFORE suffix/text scoring. Max4concurrent. No nativeSAT/globaloptimum.
Environment pinned NumPy2.2.6/Numba0.61.2;recordactualruntime,source/array hashes.

Preflight:128seeded random60class training layouts compare JITdelta vs scalar
fullscore for reassignment/swap includingcommit/restore;newparser real negatives.
Independent normalizedLMsanity text must beatsingleconstant andunigram output
beforemodecalibration. Reuse exactGutenbergnormalization/smoothing and record
resource/modelhash;smallnumeric runtime differences are not retuned scoring.

Per-mode recoverygate FIRST:2syntheticbodytexts1027samepanellengths from final20%
offsets0/3000. Allocate ALL60classes among occurringcharacters:>=1each,greedy
frequency/(count+1),nevermoreclasses than occurrences. Shuffle classassignment
using SHA256N99|mode|plant|i seed. Encode randomclass/phase (identityexcluded),
carry via factoradic statewalk from the9actualheaderstates, but benchmarkmayuse
all120states. Up to100carrierattempts to observeall60classes FULLY;no replacement
paragraph/key if impossible. Full-key/codec roundtrip must pass. SAME8restart
fit;BOTHmustreach>=90%trainANDsuffixcharacteraccuracy and suffixscore>bestconstant.
Failure means noactual/controlsforTHATmode. Neverinfer realplaintextfromplantkey.

For each admittedmode, actual+ALL16N98pinnedheader/opening/context-preserving
global rawrenamingcontrols get samecodec+fitbudget/selection. They preserveall
rawpatterns and N97event;transformtheir fullstreams AFTERrenaming. No crib,
perpanelmap, groupfreeparam or score-basedreselection. Record eachmode suffix
rank and constantbaseline. Also compare targetMAXoveradmittedmodes of suffix
score-minus-bestconstantperchar to eachcontrol's SAMEmax (equalmodeopportunity).
Not a globalp-value and firstplacealone notmeaning. Atmost8calibration+68actual/
controlfits=76fits/608restarts/152millionproposals;no retries/extension.

After frozenkeys inspect ALLninecomplete decodedbodies. Coherent fullmessages,
predictivekey/controlseparation and an evidencedcompletecarrier/headermeaning
are required for any solution claim. Gibberish/fragments=NOLEAD/heuristicUNKNOWN,
not model/languageexclusion. Do not select newquotients/languages/formatting
afterevaluation to rewrite failure. Independentchecker importsnofitter/model:
literal permutations/cosets,source/cipherplant/control regeneration,scalar
CounterLM/scores/allrestartselection/accuracy/fulltexts/budgets/inputisolation/
keyhashes and realdamageguards. Same-agentindependentimplementation,notexternal.
Soleactualcorpusdata/corpus.json full1036SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276. No silently
substitutedfixture,HTTP/foreigncodeexecution/coreedit. Ledger/manifest/verify.
